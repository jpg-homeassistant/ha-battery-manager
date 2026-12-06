import { css, html, LitElement, nothing } from "lit";
import type { PropertyValues, TemplateResult } from "lit";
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
  origin?: string | null;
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
  manufacturer?: string | null;
  model?: string | null;
  level: number | null;
  status: Status;
  availability: Availability | "unknown" | "unavailable";
  kind: Source["kind"] | "combined";
  sets: BatterySet[];
  unassigned: Source[];
};
type Column = "device" | "room" | "level" | "status";
type Facet = "states" | "availability" | "rooms" | "kinds" | "origins" | "assignments";
type Filters = Partial<Record<Facet, string[]> & { minimum: number; maximum: number }>;
type Preferences = {
  view: "cards" | "table"; columns: Column[]; dense: boolean; grouped: boolean; indicators: boolean;
  cards: Column; cardDescending: boolean; table: Column; tableDescending: boolean;
};
type Snapshot = {
  available: boolean; items: Item[]; next_offset: number | null; total: number;
  summary?: {
    inventory: number; options: Record<Facet, string[]>; rooms: Record<string, string>;
    counts: { low: number; critical: number; devices: number; sets: number; pending: number };
  };
};
type Hass = {
  language: string;
  locale?: { language?: string };
  user?: { id: string; is_admin: boolean };
  callWS<T>(message: Record<string, unknown>): Promise<T>;
  connection: {
    subscribeMessage<T>(
      handler: (message: T) => void, message: Record<string, unknown>
    ): Promise<Unsubscribe>;
  };
};

const DOMAIN = "device_battery_manager";
const LIMIT = 100;
const COLUMNS: Column[] = ["device", "room", "level", "status"];
const DEFAULTS: Preferences = {
  view: "cards", columns: COLUMNS, dense: false, grouped: true, indicators: true,
  cards: "device", cardDescending: false, table: "device", tableDescending: false,
};
const FACETS: Facet[] = ["states", "availability", "rooms", "kinds", "origins", "assignments"];
const GLYPHS = {
  cards: "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  table: "M3 4h18v16H3z M3 9h18 M3 14h18 M9 9v11",
  filters: "M4 5h16l-6 7v5l-4 2v-7z",
  search: "M10 3a7 7 0 1 0 0 14 7 7 0 0 0 0-14z M15 15l6 6",
  close: "M5 5l14 14M19 5L5 19",
  settings: "M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8z M10 3h4l1 3 3 1 3 1v4l-3 1-1 3-1 4h-4l-1-3-3-1-3-1v-4l3-1 1-3z",
  battery: "M8 5h8v16H8z M10 3h4",
  low: "M12 3 2 21h20z M12 9v5m0 3v1",
  critical: "M6 3h12l3 3v12l-3 3H6l-3-3V6z M12 7v7m0 3v1",
  normal: "M4 12l5 5L20 6",
  unknown: "M9 8a3 3 0 1 1 4 3c-1 1-1 2-1 3m0 3v1",
  unavailable: "M4 12h16",
};
const icon = (name: keyof typeof GLYPHS) => html`
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <path d=${GLYPHS[name]}></path>
  </svg>`;
const itemKey = (item: Item) => item.device_id ?? item.unassigned[0]?.id ?? "";

class DeviceBatteryPanel extends LitElement {
  static override properties = {
    hass: { attribute: false },
    narrow: { type: Boolean },
    snapshot: { state: true },
    failed: { state: true },
    preferences: { state: true },
    filters: { state: true },
    searchDraft: { state: true },
    editing: { state: true },
    configuring: { state: true },
    editorChoice: { state: true },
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
    h1 { margin: 0; font-size: 1.35rem; }
    h2 { font-size: 1.15rem; }
    button, input, select {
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
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(14rem, 100%), 1fr)); gap: .65rem; }
    .card { text-align: start; padding: .65rem; max-inline-size: 21rem; display: grid; gap: .4rem; overflow-wrap: anywhere; }
    .table { overflow: auto; max-block-size: 72vh; }
    thead th { position: sticky; inset-block-start: 0; z-index: 1; background: var(--secondary-background-color, Canvas); }
    tbody tr:hover { background: var(--secondary-background-color, Canvas); }
    .dense th, .dense td { padding-block: .1rem; }
    .dense .card { padding: .35rem; gap: .2rem; }
    .search, .status, .level, strong, .link, .dialog-header, .icon {
      display: flex; align-items: center; gap: .4rem;
    }
    .search { flex: 1 1 12rem; min-inline-size: 0; max-inline-size: 30rem; }
    .search input { min-inline-size: 0; flex: 1; }
    .search input::-webkit-search-cancel-button { appearance: none; }
    .icon { justify-content: center; min-inline-size: 2.75rem; }
    svg { flex: none; }
    .link { border-color: transparent; background: transparent; padding-inline: .2rem; text-align: start; }
    .status[data-status="low"] svg { color: var(--warning-color, currentColor); }
    .status[data-status="critical"] svg { color: var(--error-color, currentColor); }
    .status[data-status="normal"] svg { color: var(--success-color, currentColor); }
    meter { inline-size: 4.5rem; block-size: .75rem; accent-color: var(--primary-color, Highlight); }
    .level { font-variant-numeric: tabular-nums; white-space: nowrap; }
    .dialog-header h2 { flex: 1; margin: 0; }
    .facets { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr)); gap: .4rem; }
    .sources { padding: 0; list-style: none; }
    .sources li { display: grid; gap: .2rem; border-block-end: 1px solid var(--divider-color, GrayText); padding-block: .4rem; }
    .sources .icon { justify-self: start; }
    .primary { color: var(--text-primary-color, HighlightText); background: var(--primary-color, Highlight); }
    .detail-level { font-size: 1.15rem; }
    small { display: block; color: var(--secondary-text-color, GrayText); }
    table { border-collapse: separate; border-spacing: 0; inline-size: 100%; }
    th, td { padding: .55rem; text-align: start; border-block-end: 1px solid var(--divider-color, GrayText); }
    .pagination { margin-block-start: 1.25rem; }
    dialog {
      border: 1px solid var(--divider-color, GrayText); border-radius: 1rem;
      padding: 1rem; color: inherit; background: var(--card-background-color, Canvas);
      inline-size: min(32rem, calc(100% - 3rem)); max-block-size: 80vh;
    }
    dialog::backdrop { background: rgb(0 0 0 / .55); }
    label { display: grid; gap: .35rem; margin-block: .65rem; }
    label.checkbox { display: flex; align-items: center; min-block-size: 2.75rem; }
    input[type="checkbox"] { min-block-size: 1.25rem; min-inline-size: 1.25rem; }
    fieldset { margin-block: .8rem; border: 1px solid var(--divider-color, GrayText); border-radius: .55rem; }
    legend { overflow-wrap: anywhere; }
  `;

  declare hass?: Hass;
  declare narrow: boolean;
  private declare snapshot?: Snapshot;
  private declare failed: boolean;
  private declare preferences: Preferences;
  private declare filters: Filters;
  private declare searchDraft: string;
  private declare editing?: Source;
  private declare configuring: boolean;
  private declare editorChoice: string;
  private search = "";
  private debounce?: ReturnType<typeof setTimeout>;
  private preferencesUser?: string;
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
    this.preferences = DEFAULTS;
    this.filters = {};
    this.searchDraft = "";
    this.editorChoice = "";
    this.configuring = false;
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
    clearTimeout(this.debounce);
    this.connection = undefined;
  }

  protected override shouldUpdate(changed: PropertyValues<this>): boolean {
    if (changed.size !== 1 || !changed.has("hass")) return true;
    const previous = changed.get("hass");
    return previous?.connection !== this.hass?.connection ||
      (previous?.locale?.language || previous?.language) !== this.locale ||
      previous?.user?.is_admin !== this.hass?.user?.is_admin ||
      previous?.user?.id !== this.hass?.user?.id;
  }

  protected override updated(): void {
    const user = this.hass?.user?.id;
    const userChanged = this.preferencesUser !== user;
    if (userChanged) {
      this.preferencesUser = user;
      this.preferences = this.readPreferences();
    }
    if (this.hass && (userChanged || this.connection !== this.hass.connection)) this.refreshQuery();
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
      {
        type: `${DOMAIN}/subscribe_inventory`, offset: this.offset, limit: LIMIT,
        search: this.search, filters: this.filters, summary: true, order_by: this.orderBy,
        sort: this.descending ? "desc" : "asc",
      },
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

  private refreshQuery(): void {
    this.offset = 0;
    this.snapshot = undefined;
    this.subscribe();
  }

  private get orderBy(): Column {
    return this.preferences[this.preferences.view];
  }

  private get descending(): boolean {
    return this.preferences.view === "cards"
      ? this.preferences.cardDescending : this.preferences.tableDescending;
  }

  private readPreferences(): Preferences {
    if (!this.preferencesUser) return DEFAULTS;
    try {
      const data: Partial<Preferences> = JSON.parse(
        localStorage.getItem(`${DOMAIN}:view:${this.preferencesUser}`) || "{}",
      );
      const columns = [...new Set((Array.isArray(data.columns) ? data.columns : COLUMNS)
        .filter((column) => COLUMNS.includes(column)))];
      return {
        view: data.view === "table" ? "table" : "cards",
        columns: [...columns, ...COLUMNS.filter(
          (column) => (column === "device" || column === "status") && !columns.includes(column),
        )],
        dense: data.dense === true, grouped: data.grouped !== false, indicators: data.indicators !== false,
        cards: data.cards && COLUMNS.includes(data.cards) ? data.cards : "device",
        table: data.table && COLUMNS.includes(data.table) ? data.table : "device",
        cardDescending: data.cardDescending === true, tableDescending: data.tableDescending === true,
      };
    } catch { return DEFAULTS; }
  }

  private setPreferences(patch: Partial<Preferences>): void {
    const order = this.orderBy;
    const descending = this.descending;
    this.preferences = { ...this.preferences, ...patch };
    if (this.preferencesUser) {
      try {
        localStorage.setItem(`${DOMAIN}:view:${this.preferencesUser}`, JSON.stringify(this.preferences));
      } catch { /* The current session still keeps the preferences. */ }
    }
    if (order !== this.orderBy || descending !== this.descending) this.refreshQuery();
  }

  private setOrder(column: Column): void {
    const descending = column === this.orderBy && !this.descending;
    this.setPreferences(this.preferences.view === "cards"
      ? { cards: column, cardDescending: descending }
      : { table: column, tableDescending: descending });
  }

  private setSearch(value: string, immediate = false): void {
    this.searchDraft = value;
    clearTimeout(this.debounce);
    const apply = () => {
      const next = this.searchDraft.trim();
      if (next === this.search) return;
      this.search = next;
      this.refreshQuery();
    };
    if (immediate) apply();
    else this.debounce = setTimeout(apply, 220);
  }

  private clearFilters(): void {
    clearTimeout(this.debounce);
    this.search = this.searchDraft = "";
    this.filters = {};
    this.refreshQuery();
    this.renderRoot.querySelector<HTMLInputElement>("input[type=search]")?.focus();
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

  private level(percent: number | null | undefined) {
    if (percent == null) return nothing;
    const label = new Intl.NumberFormat(this.locale, {
      style: "percent", maximumFractionDigits: 1,
    }).format(percent / 100);
    return html`<span class="level"><meter min="0" max="100" .value=${percent}
      aria-label=${this.t("level")}></meter><span>${label}</span></span>`;
  }

  private status(status: Status, availability?: Item["availability"]) {
    return html`<span class="status" data-status=${status}>${icon(status)}${this.t(status)}</span>
      ${availability === "partial" ? html`<small>${this.t("partial")}</small>` : nothing}`;
  }

  private statusFor(item: Item) {
    return html`${this.status(item.status, item.availability)}
      ${item.unassigned.length ? html`<small>${this.t("unassigned")}</small>` : nothing}`;
  }

  private iconButton(name: keyof typeof GLYPHS, label: string, action: () => void) {
    return html`<button class="icon" type="button" aria-label=${label} title=${label}
      @click=${action}>${icon(name)}</button>`;
  }

  private dialogHeader(title: string, extra: TemplateResult | typeof nothing = nothing) {
    return html`<header class="dialog-header"><h2>${title}</h2><span>${extra}</span>
      ${this.iconButton("close", this.t("close"), () => this.closeDialog())}</header>`;
  }

  private closeDialog(): void {
    this.renderRoot.querySelector<HTMLDialogElement>("dialog[open]")?.close();
  }

  private filterLabel(facet: Facet, value: string): string {
    if (facet === "rooms") return this.snapshot?.summary?.rooms[value] ?? this.t("unplaced");
    if (facet === "origins") return value;
    return this.t(value as Message);
  }

  private applyFilters(event: SubmitEvent): void {
    event.preventDefault();
    const data = new FormData(event.currentTarget as HTMLFormElement);
    const filters: Filters = {};
    for (const facet of FACETS) {
      const selected = data.getAll(facet).map(String);
      if (selected.length) filters[facet] = selected;
    }
    for (const key of ["minimum", "maximum"] as const) {
      const value = data.get(key);
      if (value) filters[key] = Number(value);
    }
    if ((filters.minimum ?? 0) > (filters.maximum ?? 100)) {
      const maximum = (event.currentTarget as HTMLFormElement).elements.namedItem("maximum");
      if (maximum instanceof HTMLInputElement) {
        maximum.setCustomValidity(this.t("invalidRange"));
        maximum.reportValidity();
      }
      return;
    }
    clearTimeout(this.debounce);
    this.search = this.searchDraft.trim();
    this.filters = filters;
    this.closeDialog();
    this.refreshQuery();
  }

  private renderFilters() {
    return html`<dialog id="filters" aria-label=${this.t("filters")}>
      ${this.dialogHeader(this.t("filters"))}
      <form @submit=${this.applyFilters}>
        <div class="facets">${FACETS.map((facet) => {
          const options = [...new Set([
            ...(this.snapshot?.summary?.options[facet] ?? []), ...(this.filters[facet] ?? []),
          ])];
          return options.length ? html`<fieldset><legend>${this.t(facet)}</legend>
            ${options.map((value) => html`
              <label class="checkbox"><input type="checkbox" name=${facet} .value=${value}
                .checked=${this.filters[facet]?.includes(value) ?? false}>
                ${this.filterLabel(facet, value)}</label>`)}
          </fieldset>` : nothing;
        })}</div>
        <fieldset><legend>${this.t("range")}</legend><div class="controls">
          ${(["minimum", "maximum"] as const).map((field) => html`
            <label>${this.t(field)}<input name=${field} type="number" min="0" max="100"
              .value=${String(this.filters[field] ?? "")}
              @input=${(event: Event) => {
                const form = (event.currentTarget as HTMLInputElement).form;
                const maximum = form?.elements.namedItem("maximum");
                if (maximum instanceof HTMLInputElement) maximum.setCustomValidity("");
              }}></label>`)}
        </div></fieldset>
        <footer class="controls">
          <button type="button" @click=${(event: Event) => {
            const form = (event.currentTarget as HTMLButtonElement).form;
            form?.querySelectorAll("input").forEach((input) => {
              if (input.type === "checkbox") input.checked = false;
              else { input.value = ""; input.setCustomValidity(""); }
            });
          }}>${this.t("resetFilters")}</button>
          <button type="button" @click=${() => this.closeDialog()}>${this.t("cancel")}</button>
          <button class="primary" type="submit">${this.t("apply")}</button>
        </footer>
      </form>
    </dialog>`;
  }

  private showDialog(id: string): void {
    this.renderRoot.querySelector<HTMLDialogElement>(`#${id}`)?.showModal();
  }

  private async openDetails(item: Item): Promise<void> {
    this.selected = itemKey(item);
    this.configuring = false;
    this.editing = undefined;
    this.saveFailed = false;
    await this.updateComplete;
    this.showDialog("details");
  }

  private async assign(source: Source, assignment: string | null): Promise<void> {
    this.saving = true;
    this.saveFailed = false;
    try {
      await this.hass?.callWS({ type: `${DOMAIN}/assign_source`, source_id: source.id, assignment });
      this.editing = undefined;
    } catch {
      this.saveFailed = true;
    } finally {
      this.saving = false;
    }
  }

  private openFilters(): void {
    this.renderRoot.querySelectorAll<HTMLInputElement>("#filters input").forEach((input) => {
      if (input.type === "checkbox") {
        input.checked = this.filters[input.name as Facet]?.includes(input.value) ?? false;
      } else {
        input.value = String(this.filters[input.name as "minimum" | "maximum"] ?? "");
        input.setCustomValidity("");
      }
    });
    this.showDialog("filters");
  }

  private renderSource(source: Source, item: Item, assignment: string | null) {
    return html`<li><strong>${this.sourceName(source)}</strong>
      <small>${this.t(source.kind)}${source.origin ? ` · ${source.origin}` : ""}</small>
      ${this.level(source.percent)} ${this.status(source.status)}
      ${this.configuring && this.hass?.user?.is_admin && item.device_id ? this.iconButton(
        "settings", `${this.t("configure")}: ${this.sourceName(source)}`, () => {
          this.editing = source;
          this.editorChoice = assignment !== null ? `existing:${assignment}`
            : item.unassigned.includes(source) ? "pending" : "automatic";
          void this.updateComplete.then(() =>
            this.renderRoot.querySelector<HTMLSelectElement>("#assignment-choice")?.focus());
        },
      ) : nothing}</li>`;
  }

  private renderDetails(item: Item | undefined) {
    const source = item && this.editing
      ? [...item.unassigned, ...item.sets.flatMap((set) => set.sources)].find(
          (candidate) => candidate.id === this.editing?.id,
        ) : undefined;
    const groups = [...new Set(item?.sets.flatMap(
      (set) => set.assignment_id ? [set.assignment_id] : [],
    ) ?? [])];
    return html`<dialog id="details" aria-label=${item ? this.itemTitle(item) : this.t("details")}
      @close=${() => { this.editing = undefined; this.configuring = false; }}>
      ${this.dialogHeader(item ? this.itemTitle(item) : this.t("details"), html`
        ${this.hass?.user?.is_admin && item?.device_id
          ? this.iconButton("settings", this.t(this.configuring ? "back" : "configureDevice"), () => {
            this.configuring = !this.configuring;
            this.editing = undefined;
          }) : icon("battery")}
      `)}
      ${item ? html`
        ${item.area || item.manufacturer || item.model ? html`<p class="meta">
          ${[item.area?.name, item.manufacturer, item.model].filter(Boolean).join(" · ")}</p>` : nothing}
        ${source && this.hass?.user?.is_admin && item.device_id ? html`
          <form @submit=${(event: SubmitEvent) => {
            event.preventDefault();
            const data = new FormData(event.currentTarget as HTMLFormElement);
            const choice = String(data.get("choice"));
            const name = choice === "new" ? String(data.get("name")).trim() : "";
            if (choice === "new" && !name) return;
            void this.assign(source, choice === "new" ? name : choice.startsWith("existing:")
              ? choice.slice("existing:".length) : choice === "pending" ? "" : null);
          }}>
            <h3>${this.t("configure")} · ${this.sourceName(source)}</h3>
            <label>${this.t("assignment")}<select id="assignment-choice" name="choice"
              @change=${(event: Event) => this.editorChoice = (event.target as HTMLSelectElement).value}>
              <option value="automatic" ?selected=${this.editorChoice === "automatic"}>${this.t("reset")}</option>
              <option value="pending" ?selected=${this.editorChoice === "pending"}>${this.t("pending")}</option>
              ${groups.map((name) => html`<option value=${`existing:${name}`} ?selected=${this.editorChoice === `existing:${name}`}>${name}</option>`)}
              <option value="new" ?selected=${this.editorChoice === "new"}>${this.t("createSet")}</option>
            </select></label>
            ${this.editorChoice === "new" ? html`
              <label>${this.t("assignment")}<input name="name" maxlength="48" required></label>`
              : nothing}
            <footer class="controls">
              <button type="button" @click=${() => this.editing = undefined}>${this.t("back")}</button>
              <button class="primary" type="submit" ?disabled=${this.saving}>${this.t("save")}</button>
            </footer>
          </form>` : html`
          ${this.configuring ? html`<h3>${this.t("configureDevice")}</h3>` : html`
            <div class="detail-level">${this.level(item.level)} ${this.statusFor(item)}</div>
            <p>${this.t(item.kind)} · ${this.t(item.availability)}</p>`}
          <h3>${this.t("reading")}</h3>
          ${item.sets.map((set) => html`
            ${set.assignment_id ? html`<h4>${set.assignment_id}</h4>` : nothing}
            <ul class="sources">${set.sources.map((row) =>
              this.renderSource(row, item, set.assignment_id))}</ul>`)}
          ${item.unassigned.length ? html`<h4>${this.t("unassigned")}</h4>
            <ul class="sources">${item.unassigned.map((row) => this.renderSource(row, item, null))}</ul>`
            : nothing}
        `}
      ` : nothing}
      ${this.saveFailed ? html`<p role="alert">${this.t("saveError")}</p>` : nothing}
    </dialog>`;
  }

  private renderPreferences() {
    return html`<dialog id="presentation" aria-label=${this.t("presentation")}>
      ${this.dialogHeader(this.t("presentation"))}
      ${(["grouped", "dense", "indicators"] as const).map((field) => html`<label class="checkbox">
        <input type="checkbox" .checked=${this.preferences[field]} @change=${(event: Event) =>
          this.setPreferences({ [field]: (event.target as HTMLInputElement).checked })}>
        ${this.t(field)}</label>`)}
      <label>${this.t("cardsOrder")}<select
        @change=${(event: Event) => this.setPreferences({
          cards: (event.target as HTMLSelectElement).value as Column,
        })}>
        ${COLUMNS.map((column) => html`<option value=${column} ?selected=${this.preferences.cards === column}>${this.t(column)}</option>`)}
      </select></label>
      <label class="checkbox"><input type="checkbox" .checked=${this.preferences.cardDescending}
        @change=${(event: Event) => this.setPreferences({
          cardDescending: (event.target as HTMLInputElement).checked,
        })}>${this.t("reverse")}</label>
      <fieldset><legend>${this.t("columns")}</legend>
        ${(["room", "level"] as const).map((column) => html`<label class="checkbox">
          <input type="checkbox" .checked=${this.preferences.columns.includes(column)}
            @change=${(event: Event) => this.setPreferences({
              columns: (event.target as HTMLInputElement).checked
                ? [...this.preferences.columns, column]
                : this.preferences.columns.filter((value) => value !== column),
            })}>${this.t(column)}</label>`)}
        <ol>${this.preferences.columns.map((column, index) => html`<li>
          ${this.t(column)} ${index ? html`<button type="button"
            aria-label=${`${this.t("moveEarlier")}: ${this.t(column)}`}
            @click=${() => {
              const columns = [...this.preferences.columns];
              [columns[index - 1], columns[index]] = [columns[index], columns[index - 1]];
              this.setPreferences({ columns });
            }}>↑</button>` : nothing}</li>`)}</ol>
      </fieldset>
    </dialog>`;
  }

  private cell(item: Item, column: Column) {
    switch (column) {
      case "device": return html`<th scope="row"><button class="link" aria-haspopup="dialog"
        @click=${() => void this.openDetails(item)}>${icon("battery")}${this.itemTitle(item)}</button></th>`;
      case "room": return html`<td>${this.area(item)}</td>`;
      case "level": return html`<td>${this.level(item.level)}</td>`;
      case "status": return html`<td>${this.statusFor(item)}</td>`;
    }
  }

  protected override render() {
    const rtl = /^(ar|fa|he|ur|yi|ps|sd)(-|$)/i.test(this.locale);
    const items = this.snapshot?.items ?? [];
    const rooms = new Map<string, { name: string; items: Item[] }>();
    for (const item of items) {
      const key = this.preferences.grouped ? item.area?.id ?? "" : "";
      const group = rooms.get(key);
      if (group) group.items.push(item);
      else rooms.set(key, { name: this.area(item), items: [item] });
    }
    const selected = items.find((item) => itemKey(item) === this.selected);
    const total = this.snapshot?.total ?? 0;
    const number = new Intl.NumberFormat(this.locale);
    const plural = new Intl.PluralRules(this.locale).select(total);
    const count = this.t(plural === "one" ? "countOne" : "countOther")
      .replace("{count}", number.format(total));
    const active = Object.keys(this.filters).length;
    const summary = this.snapshot?.summary;

    return html`
      <main lang=${this.locale} dir=${rtl ? "rtl" : "ltr"} class=${this.preferences.dense ? "dense" : ""}>
        ${this.narrow ? html`<a href="/">${this.t("home")}</a>` : nothing}
        <header class="controls top">
          <h1>${this.t("title")}</h1>
          <div class="search">${icon("search")}<input type="search" maxlength="128"
            aria-label=${this.t("search")} placeholder=${this.t("search")} .value=${this.searchDraft}
            @input=${(event: Event) => this.setSearch((event.target as HTMLInputElement).value)}>
            ${this.searchDraft ? this.iconButton("close", this.t("clearSearch"), () => {
              this.setSearch("", true);
              this.renderRoot.querySelector<HTMLInputElement>("input[type=search]")?.focus();
            }) : nothing}
          </div>
          ${(["cards", "table"] as const).map((view) => html`<button class="icon" type="button"
            aria-label=${this.t(view)} title=${this.t(view)} aria-pressed=${this.preferences.view === view}
            @click=${() => this.setPreferences({ view })}>${icon(view)}</button>`)}
          <button type="button" class="icon" aria-haspopup="dialog"
            aria-label=${active ? `${this.t("filters")} (${number.format(active)})` : this.t("filters")}
            title=${this.t("filters")} @click=${() => this.openFilters()}>
            ${icon("filters")}${active ? number.format(active) : nothing}</button>
          ${this.iconButton("settings", this.t("presentation"), () => this.showDialog("presentation"))}
          ${active || this.searchDraft ? html`<button class="link" type="button"
            @click=${() => this.clearFilters()}>${this.t("clearFilters")}</button>` : nothing}
        </header>
        <div class="controls summary">
          <p role="status">${this.failed ? this.t("loadError") : !this.snapshot
            ? this.t("loading") : !this.snapshot.available ? this.t("offline")
            : total ? count : summary?.inventory ? this.t("empty") : this.t("noInventory")}</p>
          ${this.preferences.indicators && summary ? html`
            <span class="status" data-status="low">${icon("low")}${this.t("low")} ${number.format(summary.counts.low)}</span>
            <span class="status" data-status="critical">${icon("critical")}${this.t("critical")} ${number.format(summary.counts.critical)}</span>
            <span>${this.t("devicesCount")} ${number.format(summary.counts.devices)} ·
              ${this.t("setsCount")} ${number.format(summary.counts.sets)} ·
              ${this.t("sourcesCount")} ${number.format(summary.counts.pending)}</span>` : nothing}
        </div>
        ${this.preferences.view === "cards" ? [...rooms.values()].map(({ name, items: group }) => html`
          <section>${this.preferences.grouped ? html`<h2>${name}</h2>` : nothing}
            <div class="grid">${group.map((item) => html`
              <button class="card" aria-haspopup="dialog" @click=${() => void this.openDetails(item)}>
                <strong>${icon("battery")}${this.itemTitle(item)}</strong>
                ${this.level(item.level)}${this.statusFor(item)}
              </button>`)}</div></section>`) : items.length ? html`
          <div class="table"><table>
            <thead><tr>${this.preferences.columns.map((column) => html`
              <th scope="col" aria-sort=${this.orderBy === column
                ? this.descending ? "descending" : "ascending" : "none"}>
                <button class="link" @click=${() => this.setOrder(column)}>
                  ${this.t(column)}<span aria-hidden="true">${this.orderBy === column
                    ? this.descending ? "↓" : "↑" : "↕"}</span>
                </button></th>`)}</tr></thead>
            <tbody>${items.map((item) => html`<tr>${this.preferences.columns.map(
              (column) => this.cell(item, column),
            )}</tr>`)}</tbody>
          </table></div>` : nothing}
        ${this.offset || this.snapshot?.next_offset != null ? html`
          <nav class="controls pagination" aria-label=${this.t("pagination")}>
            <button ?disabled=${this.offset === 0} @click=${() => this.go(-LIMIT)}>${this.t("previous")}</button>
            <button ?disabled=${this.snapshot?.next_offset == null} @click=${() => this.go(LIMIT)}>${this.t("next")}</button>
          </nav>` : nothing}
        ${this.renderFilters()}${this.renderPreferences()}${this.renderDetails(selected)}
      </main>`;
  }
}

if (!customElements.get("device-battery-manager-panel")) {
  customElements.define("device-battery-manager-panel", DeviceBatteryPanel);
}
