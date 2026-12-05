import { css, html, LitElement, nothing } from "lit";
import type { PropertyValues } from "lit";
import english from "./en.json";
import spanish from "./es.json";

type Message = keyof typeof english;
const catalogs: Record<string, Record<Message, string>> = { en: english, es: spanish };
type Status = "normal" | "low" | "critical" | "unknown" | "unavailable";
type Availability = "complete" | "partial" | "no_data";
type Unsubscribe = () => Promise<void>;
type Source = {
  id: string;
  entity_id: string;
  name: string | null;
  kind: "percent" | "binary";
  status: Status;
  percent: number | null;
};
type BatterySet = {
  assignment_id: string | null;
  status: Status;
  availability: Availability;
  sources: Source[];
};
type Item = {
  device_id: string | null;
  name: string | null;
  area: { id: string; name: string } | null;
  sets: BatterySet[];
  unassigned: Source[];
};
type Snapshot = { available: boolean; items: Item[]; next_offset: number | null };
type Hass = {
  language: string;
  locale?: { language?: string };
  user?: { is_admin: boolean };
  callWS<T>(message: Record<string, unknown>): Promise<T>;
  connection: {
    subscribeMessage<T>(
      handler: (message: T) => void, message: Record<string, unknown>
    ): Promise<Unsubscribe>;
  };
};

const DOMAIN = "device_battery_manager";
const LIMIT = 100;
const itemKey = (item: Item) => item.device_id ?? item.unassigned[0]?.id ?? "";

class DeviceBatteryPanel extends LitElement {
  static override properties = {
    hass: { attribute: false },
    narrow: { type: Boolean },
    snapshot: { state: true },
    failed: { state: true },
    view: { state: true },
    lowOnly: { state: true },
    search: { state: true },
    descending: { state: true },
    offset: { state: true },
    selected: { state: true },
    saving: { state: true },
    saveFailed: { state: true },
  };

  static override styles = css`
    :host {
      display: block;
      color: var(--primary-text-color, #202124);
      background: var(--primary-background-color, #fff);
      min-block-size: 100%;
      color-scheme: light dark;
    }
    main { padding: clamp(1rem, 3vw, 2rem); max-inline-size: 90rem; margin-inline: auto; }
    a { color: inherit; display: inline-flex; min-block-size: 2.75rem; align-items: center; }
    h1 { margin-block: 0 1rem; font-size: clamp(1.6rem, 3vw, 2.2rem); }
    h2 { font-size: 1.15rem; }
    button, input {
      font: inherit; color: inherit; background: var(--card-background-color, Canvas);
      border: 1px solid var(--divider-color, GrayText); border-radius: .5rem;
      padding: .5rem .75rem; min-block-size: 2.75rem;
    }
    button { cursor: pointer; }
    button:disabled { cursor: default; opacity: .65; }
    button[aria-pressed="true"] { border-color: currentColor; font-weight: 700; }
    :focus-visible { outline: 2px solid currentColor; outline-offset: 3px; }
    .controls { display: flex; flex-wrap: wrap; align-items: center; gap: .55rem; }
    .summary, .meta { color: var(--secondary-text-color, GrayText); }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(16rem, 100%), 1fr)); gap: .75rem; }
    .card { text-align: start; padding: 1rem; display: grid; gap: .4rem; overflow-wrap: anywhere; }
    .table { overflow-x: auto; }
    table { border-collapse: collapse; inline-size: 100%; }
    th, td { padding: .55rem; text-align: start; border-block-end: 1px solid var(--divider-color, GrayText); }
    .pagination { margin-block-start: 1.25rem; }
    dialog {
      border: 1px solid var(--divider-color, GrayText); border-radius: 1rem;
      padding: 1rem; color: inherit; background: var(--card-background-color, Canvas);
      inline-size: min(32rem, calc(100% - 3rem)); max-block-size: 80vh;
    }
    dialog::backdrop { background: rgb(0 0 0 / .55); }
    label { display: grid; gap: .35rem; margin-block: .65rem; }
    label.checkbox { display: flex; align-items: center; }
    input[type="checkbox"] { min-block-size: 1.25rem; min-inline-size: 1.25rem; }
    fieldset { margin-block: .8rem; border: 1px solid var(--divider-color, GrayText); border-radius: .55rem; }
    legend { overflow-wrap: anywhere; }
  `;

  declare hass?: Hass;
  declare narrow: boolean;
  private declare snapshot?: Snapshot;
  private declare failed: boolean;
  private declare view: "cards" | "table";
  private declare lowOnly: boolean;
  private declare search: string;
  private declare descending: boolean;
  private declare offset: number;
  private declare selected: string;
  private declare saving: boolean;
  private declare saveFailed: boolean;
  private connection?: Hass["connection"];
  private generation = 0;
  private unsubscribe?: Unsubscribe;

  constructor() {
    super();
    this.narrow = false;
    this.view = "cards";
    this.lowOnly = false;
    this.search = "";
    this.descending = false;
    this.offset = 0;
    this.selected = "";
    this.failed = false;
    this.saving = false;
    this.saveFailed = false;
  }

  override connectedCallback(): void {
    super.connectedCallback();
    if (this.hass) this.subscribe();
  }

  override disconnectedCallback(): void {
    super.disconnectedCallback();
    this.stop();
    this.connection = undefined;
  }

  protected override shouldUpdate(changed: PropertyValues<this>): boolean {
    if (changed.size !== 1 || !changed.has("hass")) return true;
    const previous = changed.get("hass");
    return previous?.connection !== this.hass?.connection ||
      (previous?.locale?.language || previous?.language) !== this.locale ||
      previous?.user?.is_admin !== this.hass?.user?.is_admin;
  }

  protected override updated(): void {
    if (this.hass && this.connection !== this.hass.connection) this.subscribe();
  }

  private stop(): void {
    this.generation++;
    if (this.unsubscribe) void this.unsubscribe().catch(() => undefined);
    this.unsubscribe = undefined;
  }

  private subscribe(): void {
    if (!this.hass || !this.isConnected) return;
    this.stop();
    this.connection = this.hass.connection;
    const generation = this.generation;
    this.failed = false;
    void this.connection.subscribeMessage<Snapshot>(
      (snapshot) => {
        if (generation !== this.generation) return;
        this.snapshot = snapshot;
        if (snapshot.available && !snapshot.items.length && this.offset > 0) this.go(-LIMIT);
      },
      { type: `${DOMAIN}/subscribe_inventory`, offset: this.offset, limit: LIMIT },
    ).then((unsubscribe) => {
      if (generation === this.generation) this.unsubscribe = unsubscribe;
      else void unsubscribe().catch(() => undefined);
    }).catch(() => {
      if (generation === this.generation) this.failed = true;
    });
  }

  private go(delta: number): void {
    this.offset = Math.max(0, this.offset + delta);
    this.snapshot = undefined;
    this.subscribe();
  }

  private get locale(): string {
    return this.hass?.locale?.language || this.hass?.language || "en";
  }

  private t(key: Message): string {
    return (catalogs[this.locale] ?? catalogs[this.locale.split("-")[0]] ?? english)[key];
  }

  private itemTitle(item: Item): string {
    return item.name || item.unassigned[0]?.name || item.unassigned[0]?.entity_id || this.t("device");
  }

  private area(item: Item): string {
    return item.area?.name ?? this.t("unplaced");
  }

  private sourceName(source: Source): string {
    return source.name || source.entity_id;
  }

  private isLow(item: Item): boolean {
    const low = (status: Status) => status === "low" || status === "critical";
    return item.sets.some((set) => low(set.status)) || item.unassigned.some((source) => low(source.status));
  }

  private describe(item: Item): string {
    return [
      ...item.sets.map((set) => {
        const readings = set.sources.filter((source) => source.percent !== null);
        const format = new Intl.NumberFormat(this.locale, { style: "percent", maximumFractionDigits: 1 });
        const percent = readings.length === 1 ? readings[0].percent : null;
        return [
          percent === null ? null : format.format(percent / 100),
          this.t(set.status),
          set.availability === "complete" ? null : this.t(set.availability),
        ].filter((part) => part !== null).join(" · ");
      }),
      ...(item.unassigned.length ? [this.t("unassigned")] : []),
    ].join(" · ");
  }

  private showDialog(id: string): void {
    this.renderRoot.querySelector<HTMLDialogElement>(`#${id}`)?.showModal();
  }

  private async openDetails(item: Item): Promise<void> {
    this.selected = itemKey(item);
    this.saveFailed = false;
    await this.updateComplete;
    this.showDialog("details");
  }

  private async assign(source: Source, assignment: string | null): Promise<void> {
    this.saving = true;
    this.saveFailed = false;
    try {
      await this.hass?.callWS({ type: `${DOMAIN}/assign_source`, source_id: source.id, assignment });
    } catch {
      this.saveFailed = true;
    } finally {
      this.saving = false;
    }
  }

  private renderSource(source: Source, item: Item, assignment: string | null) {
    const format = new Intl.NumberFormat(this.locale, { style: "percent", maximumFractionDigits: 1 });
    return html`
      <fieldset>
        <legend>${this.sourceName(source)}</legend>
        <p>${this.t(source.kind)} · ${this.t(source.status)}
          ${source.percent === null ? nothing : format.format(source.percent / 100)}</p>
        ${this.hass?.user?.is_admin && item.device_id ? html`
          <form @submit=${(event: SubmitEvent) => {
            event.preventDefault();
            const name = new FormData(event.currentTarget as HTMLFormElement).get("assignment");
            if (typeof name === "string" && name.trim()) void this.assign(source, name.trim());
          }}>
            <label>${this.t("assignment")}
              <input name="assignment" maxlength="48" required .value=${assignment ?? ""}
                aria-describedby="assignment-help">
            </label>
            <div class="controls">
              <button type="submit" ?disabled=${this.saving}>${this.t("save")}</button>
              ${assignment ? html`<button type="button" ?disabled=${this.saving}
                @click=${() => void this.assign(source, null)}>${this.t("reset")}</button>` : nothing}
            </div>
          </form>` : nothing}
      </fieldset>
    `;
  }

  protected override render() {
    const rtl = /^(ar|fa|he|ur|yi|ps|sd)(-|$)/i.test(this.locale);
    const all = this.snapshot?.items ?? [];
    const query = this.search.trim().toLocaleLowerCase(this.locale);
    const collator = new Intl.Collator(this.locale, { numeric: true });
    const items = all.filter((item) =>
      (!this.lowOnly || this.isLow(item)) &&
      (!query || `${this.itemTitle(item)} ${this.area(item)}`.toLocaleLowerCase(this.locale).includes(query)),
    ).sort((left, right) => (this.descending ? -1 : 1) * collator.compare(this.itemTitle(left), this.itemTitle(right)));
    const rooms = new Map<string, Item[]>();
    for (const item of items) {
      const room = this.area(item);
      const group = rooms.get(room);
      if (group) group.push(item);
      else rooms.set(room, [item]);
    }
    const selected = all.find((item) => itemKey(item) === this.selected);
    const number = new Intl.NumberFormat(this.locale).format(items.length);
    const plural = new Intl.PluralRules(this.locale).select(items.length);
    const count = this.t(plural === "one" ? "countOne" : "countOther").replace("{count}", number);

    return html`
      <main lang=${this.locale} dir=${rtl ? "rtl" : "ltr"}>
        ${this.narrow ? html`<a href="/">${this.t("home")}</a>` : nothing}
        <h1>${this.t("title")}</h1>
        <div class="controls">
          <button aria-pressed=${this.view === "cards"} @click=${() => this.view = "cards"}>${this.t("cards")}</button>
          <button aria-pressed=${this.view === "table"} @click=${() => this.view = "table"}>${this.t("table")}</button>
          <button aria-pressed=${this.lowOnly} @click=${() => this.lowOnly = !this.lowOnly}>${this.t("lowOnly")}</button>
          <button aria-haspopup="dialog" @click=${() => this.showDialog("filters")}>${this.t("filters")}</button>
        </div>
        <p role="status" class="summary">${this.failed ? this.t("loadError") : !this.snapshot
          ? this.t("loading") : !this.snapshot.available ? this.t("offline")
          : items.length ? `${this.t("summary")} · ${count}` : this.t("empty")}</p>
        ${this.view === "cards" ? [...rooms].map(([room, list]) => html`
          <section><h2>${room}</h2><div class="grid">${list.map((item) => html`
            <button class="card" aria-haspopup="dialog" @click=${() => void this.openDetails(item)}>
              <strong>${this.itemTitle(item)}</strong><span>${this.describe(item)}</span>
            </button>`)}</div></section>`) : items.length ? html`
          <div class="table"><table>
            <thead><tr>
              <th scope="col" aria-sort=${this.descending ? "descending" : "ascending"}>
                <button aria-label=${this.t("toggleSort")}
                  @click=${() => this.descending = !this.descending}>${this.t("device")}</button>
              </th><th scope="col">${this.t("room")}</th><th scope="col">${this.t("status")}</th>
            </tr></thead>
            <tbody>${items.map((item) => html`<tr>
              <th scope="row"><button aria-haspopup="dialog" @click=${() => void this.openDetails(item)}>
                ${this.itemTitle(item)}</button></th><td>${this.area(item)}</td><td>${this.describe(item)}</td>
            </tr>`)}</tbody>
          </table></div>` : nothing}
        ${this.offset || this.snapshot?.next_offset != null ? html`
          <nav class="controls pagination" aria-label=${this.t("summary")}>
            <button ?disabled=${this.offset === 0} @click=${() => this.go(-LIMIT)}>${this.t("previous")}</button>
            <button ?disabled=${this.snapshot?.next_offset == null} @click=${() => this.go(LIMIT)}>${this.t("next")}</button>
          </nav>` : nothing}
        <dialog id="filters" aria-labelledby="filter-title">
          <h2 id="filter-title">${this.t("filters")}</h2>
          <label>${this.t("search")}<input type="search" .value=${this.search}
            @input=${(event: Event) => this.search = (event.target as HTMLInputElement).value}></label>
          <label class="checkbox"><input type="checkbox" .checked=${this.lowOnly}
            @change=${(event: Event) => this.lowOnly = (event.target as HTMLInputElement).checked}>${this.t("lowOnly")}</label>
          <form method="dialog"><button>${this.t("close")}</button></form>
        </dialog>
        <dialog id="details" aria-labelledby="device-title">
          <h2 id="device-title">${selected ? this.itemTitle(selected) : this.t("details")}</h2>
          ${selected ? html`
            ${this.hass?.user?.is_admin && selected.device_id
              ? html`<p id="assignment-help">${this.t("assignHelp")}</p>` : nothing}
            ${selected.sets.map((set) => set.sources.map(
              (source) => this.renderSource(source, selected, set.assignment_id)))}
            ${selected.unassigned.length ? html`<h3>${this.t("unassigned")}</h3>
              ${selected.unassigned.map((source) => this.renderSource(source, selected, null))}` : nothing}
          ` : nothing}
          ${this.saveFailed ? html`<p role="alert">${this.t("saveError")}</p>` : nothing}
          <form method="dialog"><button>${this.t("close")}</button></form>
        </dialog>
      </main>`;
  }
}

if (!customElements.get("device-battery-manager-panel")) {
  customElements.define("device-battery-manager-panel", DeviceBatteryPanel);
}
