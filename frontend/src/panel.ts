import { css, html, LitElement, nothing } from "lit";
import type { PropertyValues, TemplateResult } from "lit";
import { loadMessages, languageTag } from "./messages";
import type { Message, Messages } from "./messages";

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
type BatteryParts = { battery_type: string | null; battery_quantity: number | null };
type BatteryDetails = { automatic: BatteryParts; manual: BatteryParts; ambiguous: boolean };
type PartsDraft = { id: string | null; sources: string[]; manual: BatteryParts; initial: BatteryParts; inputs?: string[]; mode: string };
const PART_KEYS = ["battery_type", "battery_quantity"] as const;
type BatterySet = {
  parts?: BatteryDetails;
  assignment_id: string | null;
  status: Status;
  availability: Availability;
  sources: Source[];
};
type Grouping = "none" | "room" | "status" | "level";
type Information = { id: string; entity_id: string; label: string; name: string; value: string; unit: string };
type CardDraft = { name: string; initialName: string; parts: PartsDraft[]; inherit: boolean; fields: string[]; information: Information[]; original: string };
type Item = {
  information?: Information[];
  orphan_parts?: BatteryDetails;
  custom_name?: string;
  original_name?: string | null;
  duplicate_area?: boolean;
  name_context?: string;
  group?: string;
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
  view: "cards" | "table"; columns: Column[]; dense: boolean; grouped?: boolean; grouping: Grouping; fullNames: boolean; advanced: boolean; fields: string[]; customized: Record<string, string[]>; indicators: boolean;
  cards: Column; cardDescending: boolean; table: Column; tableDescending: boolean;
};
type Snapshot = {
  available: boolean; items: Item[]; next_offset: number | null; total: number;
  summary?: {
    inventory: number; options: Record<Facet, string[]>; rooms: Record<string, string>;
    attention?: Record<Status | "no_data", number>; groups?: Record<string, number>;
    counts: { low: number; critical: number; devices: number; sets: number; pending: number; pending_attention: number };
  };
};
type Hass = {
  language: string;
  locale?: { language?: string };
  user?: { id: string; is_admin: boolean };
  states?: Record<string, { entity_id: string; state: string; attributes: Record<string, unknown> }>;
  formatEntityState?(state: NonNullable<Hass["states"]>[string], value?: string): string;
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
  view: "cards", columns: COLUMNS, dense: false, grouping: "room", fullNames: false, advanced: false, fields: ["level", "room"], customized: {}, indicators: true,
  cards: "device", cardDescending: false, table: "device", tableDescending: false,
};
const GROUPINGS: Grouping[] = ["room", "status", "level", "none"];
const FACETS: Facet[] = ["states", "rooms", "availability", "kinds", "origins", "assignments"];
// Material Design Icons v7.4.47. See mdi-license.md in the distributed assets.
const GLYPHS = {
  "more": "M10 5a2 2 0 1 0 4 0 2 2 0 0 0-4 0m0 7a2 2 0 1 0 4 0 2 2 0 0 0-4 0m0 7a2 2 0 1 0 4 0 2 2 0 0 0-4 0",
  "cards": "M3 4h8v7H3zm10 0h8v7h-8zM3 13h8v7H3zm10 0h8v7h-8z",
  "table": "M3 5h18v2H3zm0 6h18v2H3zm0 6h18v2H3z",
  "chevron": "M7 10L12 15L17 10H7Z",
  "expand": "M12,18.17L8.83,15L7.42,16.41L12,21L16.59,16.41L15.17,15M12,5.83L15.17,9L16.58,7.59L12,3L7.41,7.59L8.83,9L12,5.83Z",
  "collapse": "M16.59,5.41L15.17,4L12,7.17L8.83,4L7.41,5.41L12,10M7.41,18.59L8.83,20L12,16.83L15.17,20L16.58,18.59L12,14L7.41,18.59Z",
  "filters": "M6,13H18V11H6M3,6V8H21V6M10,18H14V16H10V18Z",
  "edit": "M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25m17.71-10.04a1 1 0 0 0 0-1.42l-2.5-2.5a1 1 0 0 0-1.42 0l-1.83 1.83 3.75 3.75z",
  "delete": "M6 19C6 20.1 6.9 21 8 21H16C17.1 21 18 20.1 18 19V7H6M19 4H15.5L14.5 3H9.5L8.5 4H5V6H19Z",
  "search": "M9.5,3A6.5,6.5 0 0,1 16,9.5C16,11.11 15.41,12.59 14.44,13.73L14.71,14H15.5L20.5,19L19,20.5L14,15.5V14.71L13.73,14.44C12.59,15.41 11.11,16 9.5,16A6.5,6.5 0 0,1 3,9.5A6.5,6.5 0 0,1 9.5,3M9.5,5C7,5 5,7 5,9.5C5,12 7,14 9.5,14C12,14 14,12 14,9.5C14,7 12,5 9.5,5Z",
  "back": "M20,11V13H8L13.5,18.5L12.08,19.92L4.16,12L12.08,4.08L13.5,5.5L8,11H20Z",
  "close": "M19,6.41L17.59,5L12,10.59L6.41,5L5,6.41L10.59,12L5,17.59L6.41,19L12,13.41L17.59,19L19,17.59L13.41,12L19,6.41Z",
  "settings": "M12,15.5A3.5,3.5 0 0,1 8.5,12A3.5,3.5 0 0,1 12,8.5A3.5,3.5 0 0,1 15.5,12A3.5,3.5 0 0,1 12,15.5M19.43,12.97C19.47,12.65 19.5,12.33 19.5,12C19.5,11.67 19.47,11.34 19.43,11L21.54,9.37C21.73,9.22 21.78,8.95 21.66,8.73L19.66,5.27C19.54,5.05 19.27,4.96 19.05,5.05L16.56,6.05C16.04,5.66 15.5,5.32 14.87,5.07L14.5,2.42C14.46,2.18 14.25,2 14,2H10C9.75,2 9.54,2.18 9.5,2.42L9.13,5.07C8.5,5.32 7.96,5.66 7.44,6.05L4.95,5.05C4.73,4.96 4.46,5.05 4.34,5.27L2.34,8.73C2.21,8.95 2.27,9.22 2.46,9.37L4.57,11C4.53,11.34 4.5,11.67 4.5,12C4.5,12.33 4.53,12.65 4.57,12.97L2.46,14.63C2.27,14.78 2.21,15.05 2.34,15.27L4.34,18.73C4.46,18.95 4.73,19.03 4.95,18.95L7.44,17.94C7.96,18.34 8.5,18.68 9.13,18.93L9.5,21.58C9.54,21.82 9.75,22 10,22H14C14.25,22 14.46,21.82 14.5,21.58L14.87,18.93C15.5,18.67 16.04,18.34 16.56,17.94L19.05,18.95C19.27,19.03 19.54,18.95 19.66,18.73L21.66,15.27C21.78,15.05 21.73,14.78 21.54,14.63L19.43,12.97Z",
  "battery": "M16,20H8V6H16M16.67,4H15V2H9V4H7.33A1.33,1.33 0 0,0 6,5.33V20.67C6,21.4 6.6,22 7.33,22H16.67A1.33,1.33 0 0,0 18,20.67V5.33C18,4.6 17.4,4 16.67,4Z",
  "low": "M13 14H11V9H13M13 18H11V16H13M1 21H23L12 2L1 21Z",
  "critical": "M13 13H11V7H13M11 15H13V17H11M15.73 3H8.27L3 8.27V15.73L8.27 21H15.73L21 15.73V8.27L15.73 3Z",
  "normal": "M21,7L9,19L3.5,13.5L4.91,12.09L9,16.17L19.59,5.59L21,7Z",
  "unknown": "M15.07,12.25L14.17,13.17C13.63,13.71 13.25,14.18 13.09,15H11.05C11.16,14.1 11.56,13.28 12.17,12.67L13.41,11.41C13.78,11.05 14,10.55 14,10C14,8.89 13.1,8 12,8A2,2 0 0,0 10,10H8A4,4 0 0,1 12,6A4,4 0 0,1 16,10C16,10.88 15.64,11.68 15.07,12.25M13,19H11V17H13M16.67,4H15V2H9V4H7.33A1.33,1.33 0 0,0 6,5.33V20.66C6,21.4 6.6,22 7.33,22H16.67C17.4,22 18,21.4 18,20.66V5.33C18,4.59 17.4,4 16.67,4Z",
  "unavailable": "M18 17.35L3.38 2.73L2.11 4L6 7.89V20.67A1.34 1.34 0 0 0 7.33 22H16.67A1.34 1.34 0 0 0 18 20.67V19.89L20.84 22.73L22.11 21.46M16 20H8V9.89L16 17.89M16 6V12.8L18 14.8V5.33A1.34 1.34 0 0 0 16.67 4H15V2H9V4H7.21L9.21 6Z",
};
const icon = (name: keyof typeof GLYPHS, percent?: number, binary?: Status) => html`
  <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" fill-rule="evenodd" aria-hidden="true">
    <path d=${GLYPHS[name]}></path>
    <path transform="translate(8 9) scale(.33)" d=${binary ? GLYPHS[binary] : ""}></path>
    <rect x="8" y=${20 - (percent ?? 0) * .14} width="8" height=${(percent ?? 0) * .14}></rect>
  </svg>`;
const itemKey = (item: Item) => item.device_id ?? item.unassigned[0]?.id ?? "";

const sharedKey = (item: Item) => item.device_id ?? `source:${itemKey(item)}`;

const internalState = { state: true };

class DeviceBatteryPanel extends LitElement {
  static override properties = {
    hass: { attribute: false },
    narrow: { type: Boolean },
    snapshot: internalState,
    queryState: internalState,
    filtersOpen: internalState,
    preferences: internalState,
    filters: internalState,
    searchDraft: internalState,
    editing: internalState,
    confirming: internalState,
    showOrigin: internalState,
    cardDraft: internalState,
    informationOptions: internalState,
    informationSearch: internalState,
    saved: internalState,
    configuring: internalState,
    editorChoice: internalState,
    offset: internalState,
    selected: internalState,
    saving: internalState,
    saveFailed: internalState,
  };

  static override styles = css`
    :host {
      display: block;
      --surface: var(--card-background-color, Canvas);
      --line: 1px solid var(--divider-color, GrayText);
      --space: var(--ha-space-2, .5rem);
      --accent: var(--primary-color, Highlight);
      --hover: var(--secondary-background-color, var(--surface));
      color: var(--primary-text-color, CanvasText);
      min-block-size: 100%;
    }
    a { color: inherit; }
    h1 { margin: 0; margin-inline-end: auto; overflow: hidden; white-space: nowrap;
      text-overflow: ellipsis; font-weight: var(--ha-font-weight-normal, 400); font-size: var(--ha-font-size-xl, 20px); }
    h2 { font-size: var(--ha-font-size-l, 1.1rem); }
    button, input, select, .card {
      font: inherit; color: inherit; background: var(--surface);
      border: var(--line); border-radius: var(--ha-border-radius-md, .5rem);
      padding: var(--space); min-height: 2.75rem; box-sizing: border-box;
    }
    button { min-height: max(2.75rem, var(--ha-button-height, 0px)); }
    button:disabled { color: var(--disabled-text-color, GrayText);  }
    button[aria-pressed=true], button[aria-expanded=true], [data-active] { border-color: currentColor; font-weight: 700; }
    :focus-visible { outline: 2px solid var(--ha-color-focus, currentColor); outline-offset: -2px; }
    .controls { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space); }
    .inventory-header, thead th { position: sticky; inset-block-start: 0; }
    .inventory-header { z-index: 2; background: var(--ha-panel-toolbar-background, var(--surface)); }
    .inventory { padding-inline: var(--ha-space-4, 1rem); }
    .heading { box-sizing: border-box; flex-wrap: nowrap; block-size: var(--header-height, 56px);
      padding-inline: var(--ha-space-3, 12px); border-block-end: var(--app-header-border-bottom, var(--line));
      color: var(--app-header-text-color, inherit); background: var(--app-header-background-color, var(--surface)); }
    .heading:has(a) { padding-inline: var(--space); }
    .heading .icon { flex: none; min-inline-size: 48px; min-block-size: 48px; }
    .top, .toolbar-actions {
      flex-wrap: nowrap; min-width: 0;
    }
    .top, .menu { font-family: var(--ha-font-family-body, inherit); }
    .top {
      min-height: 56px; padding-inline: var(--ha-space-4, 16px); border-block-end: var(--line);
      gap: var(--ha-space-4, 16px);
    }
    .toolbar-actions > .icon, .top input {
      min-height: 32px; border-radius: 10px;
      font-size: var(--ha-font-size-m, .875rem); line-height: var(--ha-line-height-normal, 1.25rem);
    }
    .toolbar-actions > .icon {
      flex: none; white-space: nowrap; background: transparent; padding: 0 var(--space);
      font-weight: var(--ha-font-weight-normal, 400);
      border-color: var(--outline-color, var(--divider-color));
    }
    .toolbar-actions svg { width: 18px; height: 18px; }
    #open-filters[data-active] {
      background: var(--ha-color-fill-primary-quiet-resting, var(--hover)); border-color: var(--accent);
    }
    .top input::placeholder { color: var(--ha-color-neutral-60, GrayText); opacity: 1; }
    .layout { display: flex; }
    .inventory { flex: 1; min-inline-size: 0; }
    .top .search { max-inline-size: none; }
    @media (max-width: 759px) {
      .top { display: grid; gap: var(--space); padding-block: var(--space); }
      .toolbar-actions { overflow-x: auto; scrollbar-width: none; }
    }
    .summary[data-count] { position: absolute; clip-path: inset(50%); width: 1px; height: 1px; overflow: hidden; }
    .inventory-header button:has(+ :popover-open) { background: var(--hover); }
    .menu {
      inset: 3.5rem 1rem auto; margin: 0; margin-inline-start: auto;
      inline-size: max-content; max-inline-size: calc(100vw - 2rem); max-block-size: 70dvh; overflow: auto;
      padding: var(--ha-space-1, 4px); border: var(--line);
      border-radius: var(--ha-border-radius-md, 8px);
      color: var(--primary-text-color, CanvasText); background: var(--surface);
      box-shadow: var(--ha-box-shadow-m, 0 4px 12px #0003);
      font-size: var(--ha-dropdown-font-size, var(--ha-font-size-m, 14px));
      line-height: var(--ha-line-height-normal, 1.4);
    }
    .menu button {
      inline-size: 100%; text-align: start; display: flex; align-items: center; gap: var(--space);
      border: 1px solid transparent; border-radius: var(--ha-border-radius-sm, 4px);
      min-height: var(--ha-space-10, 40px); background: transparent;
      padding: var(--ha-space-1, 4px) var(--ha-space-3, 12px);
      overflow-wrap: anywhere;
    }
    .menu button:hover:enabled { background: var(--hover); }
    .menu button[aria-pressed=true] {
      color: var(--accent); border-color: currentColor;
      background: var(--ha-color-fill-primary-quiet-resting, color-mix(in srgb, currentColor 12%, transparent));
      font-weight: var(--ha-font-weight-medium, 500);
    }
    .menu button[aria-pressed=true]:hover { background: var(--ha-color-fill-primary-quiet-hover, var(--hover)); }
    .menu [aria-description] svg { margin-inline-start: auto; rotate: 90deg; }
    .menu [data-descending] svg { rotate: -90deg; }
    .menu hr { border: 0; border-block-start: var(--line); margin-block: var(--ha-space-1, 4px); }
    @supports (position-area: block-end) {
      .menu { inset: auto; margin: 0; position-area: block-end span-inline-end; position-try-fallbacks: flip-inline, flip-block, flip-block flip-inline; }
    }
    @supports not (position-area: block-end) {
      #views { inset-block-start: var(--header-height, 56px); }
    }
    button.icon { border-radius: 50%; }
    button.icon:hover:enabled, tbody tr:is(:focus-within,:hover) { background: var(--hover); }
    tbody:has(details:not([open])) tr + tr { display: none; }
    summary > span { display: inline-flex; align-items: center; gap: var(--space); inline-size: calc(100% - 1.5rem); }
    #filters { position: sticky; inset-block-start: 7rem; margin: 0; inline-size: min(320px, 42%); border-radius: 0;
      flex: none; max-block-size: calc(100dvh - 7rem); }
    #filters footer { display: none; }
    #filters summary { border-block-end: var(--line); }
    @media (max-width: 759px) {
      #filters { position: fixed; inset: auto 0 0; inline-size: 100%; block-size: 80dvh;
        max-block-size: none; border-radius: 24px 24px 0 0; }
      #filters footer { display: flex; padding-block-end: max(var(--ha-space-4, 16px), env(safe-area-inset-bottom)); }
    }
    .summary, .meta, small { color: var(--secondary-text-color, GrayText); }
    .grid, .areas { display: grid; gap: .65rem; }
    .grid { grid-template-columns: repeat(auto-fill, minmax(min(14rem, 100%), 1fr)); }
    .areas { grid-template-columns: repeat(auto-fit,minmax(min(100%,15rem),1fr)); align-items: start; }
    .area { min-inline-size: 0; border: var(--line); border-radius: .75rem; padding: .55rem; }
    .count { margin-inline-start: auto; flex: none; display: grid; place-items: center;
      min-inline-size: 1.65rem; block-size: 1.65rem; box-sizing: border-box; padding-inline: .35rem;
      border-radius: 2rem; background: var(--divider-color, ButtonFace); font-size: .8rem; color: inherit; }
    .information-row, .information-picker button { display: flex; align-items: center;
      gap: var(--space); justify-content: space-between; }
    fieldset { min-inline-size: 0; }
    .area .grid { grid-template-columns: minmax(0, 1fr); gap: .35rem; }
    .card { text-align: start; min-width: 0; align-items: start; }
    .card > svg { width: 2rem; height: 2rem; }
    .card-body { min-inline-size: 0; flex: 1; }
    .name { display: block; min-inline-size: 0; }
    .range { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: var(--space); }

    label.checkbox.preference-switch {
      display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: .75rem;
      padding-block: .25rem; box-sizing: border-box;
    }
    .preference-switch input { margin-inline: 0; }
    .field-row { display: flex; align-items: center; gap: .25rem; }
    .field-row label { flex: 1; min-width: 0; }
    select, input { max-width: 100%; }
    footer p { width: 100%; margin: 0; }
    [dir=rtl] .back svg { transform: scaleX(-1); }

    .detail-level { display: flex; align-items: center; flex-wrap: wrap; gap: .75rem; padding-block: .6rem; }
    .dialog-body > .meta { margin-block-start: 0; }
    .battery-parts { padding-block: .6rem; border-block-end: var(--line); }
    .battery-parts h3 { margin: 0 0 .35rem; }
    .information-row, .information-picker { padding: .5rem; border-block-end: var(--line); }
    .information-actions { display: flex; }
    .information-picker button { inline-size: 100%; text-align: start; }
    .dialog-header button, .heading button, .information-actions button, .field-row button, .top .search button { background: none; border-color: transparent; }
    button.delete { color: var(--error-color, currentColor); }
    .detail-level svg { width: 1.3rem; height: 1.3rem; }
    .detail-level .level { font-size: 1.5rem; }
    .dialog-header { border-block-end: var(--line); }
    .saved { position: absolute; inset-block-end: 3.75rem; inset-inline: .75rem; pointer-events: none;
      margin: 0; padding: .6rem; border-radius: .5rem; background: var(--primary-text-color, CanvasText);
      color: var(--surface); }
    @media (max-width: 430px) { #battery-parts .range { grid-template-columns: 1fr; } }
    #name-tip { position: fixed; inset: auto; margin: 0; max-width: min(24rem, 95vw); }
    .range :is(input,select) { width: 100%; }
    input[role=switch] { --thumb: 25%; appearance: none; padding: 0; inline-size: var(--ha-switch-width, 48px);
      block-size: var(--ha-switch-size, 24px); min-height: 0; border-radius: 2rem;
      background: radial-gradient(circle at var(--thumb), currentColor calc(var(--ha-switch-thumb-size, 18px) / 2), transparent 0); }
    input[role=switch]:checked { --thumb: 75%; color: var(--accent); }
    input[role=switch]:dir(rtl) { transform: scaleX(-1); }
    @media (min-width: 601px) and (hover: hover) {
      .compact .name { overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
    }
    .table { overflow: auto; max-height: 72vh; }
    .table, thead th { background: var(--ha-data-table-background, var(--surface)); }
    thead th { z-index: 1; }
    th { max-inline-size: 22rem; }
    th[aria-sort] svg { rotate: 90deg; }
    th[aria-sort=descending] svg { rotate: -90deg; }
    .dense :is(th,td) { padding-block: .15rem; }
    tbody .link { min-height: 2rem; }
    .dense .card { padding: .35rem; }
    .search, .status, .level, strong, .link, .dialog-header, .icon {
      display: flex; align-items: center; gap: .4rem;
    }
    .search { position: relative; flex: 1 1 12rem; min-inline-size: 0; max-inline-size: 30rem; }
    .search > svg { position: absolute; inset-inline-start: .65rem; pointer-events: none; }
    .search input { min-inline-size: 0; flex: 1; padding-inline-start: 2.15rem; }
    .top .search input { padding-inline-end: 2.75rem; }
    .top .search button { position: absolute; inset-inline-end: 0; }
    .search input::-webkit-search-cancel-button { appearance: none; }
    .icon { justify-content: center; min-width: 2.75rem; }
    svg, .information-actions { flex: none; }
    .link { border-color: transparent; background: transparent; padding-inline: .2rem; text-align: start; }
    [data-status=low] svg { color: var(--warning-color, currentColor); }
    [data-status=critical] svg { color: var(--error-color, currentColor); }
    [data-status=normal] svg { color: var(--success-color, currentColor); }
    .level { font-variant-numeric: tabular-nums; white-space: nowrap; }
    .dialog-title { flex: 1; min-inline-size: 0; }
    .dialog-title h2 { margin: 0; }
    .sources { padding: 0; list-style: none; }
    .sources li { padding-block: .4rem; }
    .primary { border-radius: var(--ha-button-border-radius, 2rem); }
    .primary:not(:disabled) { color: var(--text-primary-color, HighlightText); background: var(--accent); }
    small { display: block; }
    table { border-spacing: 0; width: 100%; }
    th, td { padding: .55rem; text-align: start; border-block-end: var(--line); }
    nav { margin-top: 1rem; }
    .area { background: var(--surface); }
    dialog {
      color: inherit;
      border: var(--line); border-radius: var(--ha-dialog-border-radius, 24px);
      padding: 0; background: var(--ha-dialog-surface-background, var(--surface));
      inline-size: min(var(--ha-dialog-width-md, 580px), 95vw); max-block-size: 95dvh;
    }
    dialog[open] { display: grid; grid-template-rows: auto minmax(0, 1fr) auto; overflow: hidden; }
    dialog form { display: contents; }
    .dialog-header, .dialog-body, footer { padding: var(--ha-space-4, 16px) var(--ha-space-6, 24px); }
    .dialog-header .close { min-width: 48px; min-height: 48px; }
    @media (max-width: 450px), (max-height: 500px) {
      dialog { inline-size: 100%; block-size: 100%; max-width: none; max-height: none; border: 0; border-radius: 0; }
    }
    .dialog-body { overflow: auto; min-block-size: 0; }
    dialog footer { border-block-start: var(--line); justify-content: end; }
    summary { padding-block: .6rem; }
    button:enabled, summary, tbody tr, .preference-switch { cursor: pointer; }
    .area-options { max-block-size: 10rem; overflow: auto; }
    label[hidden] { display: none; }
    dialog::backdrop { background: rgb(0 0 0 / .55); }
    label { display: grid; gap: .35rem; margin-block: .65rem; }
    label.checkbox { display: flex; align-items: center; min-block-size: 2.75rem; margin-block: 0; }
    input[type=checkbox]:not([role=switch]) { accent-color: var(--accent); min-block-size: 1.25rem; min-inline-size: 1.25rem; }
    fieldset { margin-block: .8rem; border: var(--line); border-radius: .55rem; }
    :host { overflow-wrap: anywhere; }
  `;

  declare hass?: Hass;
  declare narrow: boolean;
  private declare snapshot?: Snapshot;
  private declare queryState?: "loading" | "loadError";
  private declare filtersOpen?: boolean;
  private declare preferences: Preferences;
  private declare filters: Filters;
  private declare searchDraft: string;
  private declare editing?: Source;
  private declare confirming?: boolean;
  private declare showOrigin?: boolean;
  #sourceInitial = "";
  #sourceGroupName = "";
  #discardTrigger?: HTMLElement;
  private declare cardDraft?: CardDraft;
  private declare informationOptions?: Information[];
  #informationState?: "loading" | "error";
  #partialSave = false;
  private declare informationSearch?: string;
  private declare saved?: string;
  #savedTimer?: ReturnType<typeof setTimeout>;
  #infoEdit?: { id: string; value: string };
  #tipTarget?: HTMLElement;
  #tipTimer?: ReturnType<typeof setTimeout>;
  private declare configuring: boolean;
  private declare editorChoice: string;
  #search = "";
  #debounce?: ReturnType<typeof setTimeout>;
  #preferencesUser?: string;
  private declare offset: number;
  private declare selected: string;
  private declare saving: boolean;
  private declare saveFailed: boolean;
  #connection?: Hass["connection"];
  #generation = 0;
  #unsubscribe?: Unsubscribe;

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
    this.queryState = "loading";
    this.saving = false;
    this.saveFailed = false;
  }

  override connectedCallback(): void {
    super.connectedCallback();
    if (this.hass) this.#subscribe();
  }

  override disconnectedCallback(): void {
    super.disconnectedCallback();
    this.#stop();
    clearTimeout(this.#debounce);
    this.#hideNameTip();
    this.#connection = undefined;
    clearTimeout(this.#savedTimer);
  }

  protected override shouldUpdate(changed: PropertyValues<this>): boolean {
    if (changed.size !== 1 || !changed.has("hass")) return true;
    const previous = changed.get("hass");
    return previous?.connection !== this.hass?.connection ||
      (previous?.locale?.language || previous?.language) !== this.#locale ||
      previous?.user?.is_admin !== this.hass?.user?.is_admin ||
      previous?.user?.id !== this.hass?.user?.id;
  }

  protected override updated(): void {
    if (this.hass && this.#messageLanguage !== this.#locale) this.#readMessages();
    const user = this.hass?.user?.id;
    const userChanged = this.#preferencesUser !== user;
    if (userChanged) {
      this.#closeDialog();
      this.selected = "";
      this.informationOptions = undefined;
      this.#exitCardSettings();
      this.#preferencesUser = user;
      this.preferences = this.#readPreferences();
    }
    if (this.hass && (userChanged || this.#connection !== this.hass.connection)) this.#refreshQuery();
  }

  #stop(): void {
    this.#generation++;
    if (this.#unsubscribe) void this.#unsubscribe().catch(() => undefined);
    this.#unsubscribe = undefined;
  }

  #subscribe(): void {
    if (!this.hass || !this.isConnected) return;
    this.#stop();
    this.#connection = this.hass.connection;
    const generation = this.#generation;
    this.queryState = "loading";
    void this.#connection.subscribeMessage<Snapshot>(
      (snapshot) => {
        if (generation !== this.#generation) return;
        this.queryState = undefined;
        this.snapshot = snapshot;
        const item = snapshot.items.find((row) => itemKey(row) === this.selected);
        if (!item && this.selected) {
          this.selected = "";
          this.#closeDialog();
        }
        if (snapshot.available && !snapshot.items.length && this.offset > 0) this.go(-LIMIT);
      },
      {
        type: `${DOMAIN}/subscribe_inventory`, offset: this.offset, limit: LIMIT,
        search: this.#search, filters: this.filters, summary: true, order_by: this.#orderBy,
        group_by: this.preferences.grouping,
        sort: this.#descending ? "desc" : "asc",
      },
    ).then((unsubscribe) => {
      if (generation === this.#generation) this.#unsubscribe = unsubscribe;
      else void unsubscribe().catch(() => undefined);
    }).catch(() => {
      if (generation === this.#generation) this.queryState = "loadError";
    });
  }

  private go(delta: number): void {
    this.#refreshQuery(Math.max(0, this.offset + delta));
  }

  #refreshQuery(offset = 0): void {
    this.offset = offset;
    this.snapshot = undefined;
    this.#subscribe();
  }

  get #orderBy(): Column {
    return this.preferences[this.preferences.view];
  }

  get #descending(): boolean {
    return this.preferences.view === "cards"
      ? this.preferences.cardDescending : this.preferences.tableDescending;
  }

  #readPreferences(): Preferences {
    if (!this.#preferencesUser) return DEFAULTS;
    try {
      const data: Partial<Preferences> = JSON.parse(
        localStorage.getItem(`${DOMAIN}:view:${this.#preferencesUser}`) || "{}",
      );
      const columns = [...new Set((Array.isArray(data.columns) ? data.columns : COLUMNS)
        .filter((column) => COLUMNS.includes(column)))];
      return {
        view: data.view === "table" ? "table" : "cards",
        columns: [...columns, ...COLUMNS.filter(
          (column) => (column === "device" || column === "status") && !columns.includes(column),
        )],
        dense: data.dense === true, fullNames: data.fullNames === true, advanced: data.advanced === true,
        fields: Array.isArray(data.fields) ? data.fields.filter((key) => ["level", "status", "room", "batteryParts"].includes(key)) : DEFAULTS.fields,
        customized: data.customized && typeof data.customized === "object" ? data.customized : {},
        grouping: data.grouping && GROUPINGS.includes(data.grouping) ? data.grouping
          : data.grouped === false ? "none" : "room", indicators: data.indicators !== false,
        cards: data.cards && COLUMNS.includes(data.cards) ? data.cards : "device",
        table: data.table && COLUMNS.includes(data.table) ? data.table : "device",
        cardDescending: data.cardDescending === true, tableDescending: data.tableDescending === true,
      };
    } catch { return DEFAULTS; }
  }

  #setPreferences(patch: Partial<Preferences>): void {
    const order = this.#orderBy;
    const descending = this.#descending;
    this.preferences = { ...this.preferences, ...patch };
    if (this.#preferencesUser) {
      try {
        localStorage.setItem(`${DOMAIN}:view:${this.#preferencesUser}`, JSON.stringify(this.preferences));
      } catch { /* The current session still keeps the preferences. */ }
    }
    if (order !== this.#orderBy || descending !== this.#descending || patch.grouping || patch.view) this.#refreshQuery();
  }

  #setOrder(column: Column): void {
    const view = this.preferences.view;
    this.#setPreferences({ [view]: column, [view === "cards" ? "cardDescending" : "tableDescending"]: column === this.#orderBy && !this.#descending });
  }

  #setSearch(value: string, immediate = false): void {
    this.searchDraft = value;
    clearTimeout(this.#debounce);
    const apply = () => {
      const next = this.searchDraft.trim();
      if (next === this.#search) return;
      this.#search = next;
      this.#refreshQuery();
    };
    if (immediate) apply();
    else this.#debounce = setTimeout(apply, 220);
  }

  #updateFilters(filters: Filters): void {
    this.filters = filters;
    this.offset = 0;
    this.#subscribe();
  }

  #messageLanguage?: string;
  #messages?: Messages;
  #translationError = false;

  get #locale(): string {
    return languageTag(this.hass?.locale?.language || this.hass?.language);
  }

  #readMessages(): void {
    const language = this.#locale;
    this.#messageLanguage = language;
    this.#translationError = false;
    this.#messages = undefined;
    void loadMessages(language).then((messages) => {
      if (this.#messageLanguage !== language) return;
      this.#messages = messages;
      this.requestUpdate();
    }, () => {
      if (this.#messageLanguage !== language) return;
      this.#translationError = true;
      this.requestUpdate();
    });
    this.requestUpdate();
  }

  #t = (key: Message): string => this.#messages?.[key] ?? "";

  #itemTitle(item: Item): string {
    return item.name || item.unassigned[0]?.name || item.unassigned[0]?.entity_id || this.#t("device");
  }

  #area(item: Item): string {
    return item.area?.name ?? this.#t("unplaced");
  }

  #sourceName(source: Source): string {
    return source.name || source.entity_id;
  }

  #formatPercent(percent: number): string {
    return new Intl.NumberFormat(this.#locale, {
      style: "percent", maximumFractionDigits: 1,
    }).format(percent / 100);
  }

  #batteryGlyph(status: Status, known: boolean) {
    return !known && (status === "unknown" || status === "unavailable") ? status : "battery";
  }

  #level(percent: number | null | undefined, status: Status) {
    const known = percent != null;
    const glyph = this.#batteryGlyph(status, known);
    const label = known ? this.#formatPercent(percent) : this.#t("noLevel");
    return html`<span class="level status" data-status=${status}>
      ${icon(glyph, percent ?? undefined, !known && glyph === "battery" ? status : undefined)}${label}</span>`;
  }

  #status(status: Status, availability?: Item["availability"]) {
    return html`<span class="status" data-status=${status}>${icon(status)}${this.#t(status)}</span>
      ${availability === "partial" ? html`<small>${this.#t("partial")}</small>` : nothing}`;
  }

  #statusFor(item: Item) {
    return html`${this.#status(item.status, item.availability)}
      ${item.unassigned.length ? html`<small>${this.#t("unassigned")}</small>` : nothing}`;
  }

  #iconButton(name: keyof typeof GLYPHS, label: string, action: () => void, disabled = false) {
    return html`<button class=${"icon " + name} type="button" aria-label=${label} title=${label} ?disabled=${disabled}
      @click=${action}>${icon(name)}</button>`;
  }

  #dialogHeader(title: string, extra: TemplateResult | typeof nothing = nothing,
    back?: Message, subtitle?: string, original?: string | null) {
    return html`<header class="dialog-header">
      ${back ? this.#iconButton("back", this.#t(back), () => this.#leaveSettings(), this.saving)
        : this.#iconButton("close", this.#t("close"), () => this.#closeDialog())}
      <div class="dialog-title"><h2 tabindex="-1">${subtitle ? html`<small>${subtitle}</small>` : nothing}${title}</h2>
      ${original ? html`<small>${this.#t("originalName")}: ${original}</small>` : nothing}</div>${extra}</header>`;
  }

  #closeDialog(): void {
    if (!this.saving) this.renderRoot.querySelector<HTMLDialogElement>("dialog[open]")?.close();
  }

  #filterLabel(facet: Facet, value: string): string {
    if (facet === "rooms") return this.snapshot?.summary?.rooms[value] ?? this.#t("unplaced");
    if (facet === "origins") return value;
    return this.#t(value as Message);
  }

  #clearRange(all = false): void {
    this.renderRoot.querySelectorAll<HTMLInputElement>("#filters input[type=number]").forEach((input) => {
      input.value = "";
      input.setCustomValidity("");
    });
    const filters = all ? {} : { ...this.filters };
    delete filters.minimum;
    delete filters.maximum;
    this.#updateFilters(filters);
  }

  #changeRange(event: Event): void {
    const form = (event.currentTarget as HTMLInputElement).form!;
    const minimum = form.elements.namedItem("minimum") as HTMLInputElement;
    const maximum = form.elements.namedItem("maximum") as HTMLInputElement;
    maximum.setCustomValidity("");
    if (!minimum.validity.valid || !maximum.validity.valid) return;
    if ((minimum.valueAsNumber || 0) > (maximum.value === "" ? 100 : maximum.valueAsNumber)) {
      maximum.setCustomValidity(this.#t("invalidRange"));
      maximum.reportValidity();
      return;
    }
    const filters = { ...this.filters };
    for (const [key, input] of [["minimum", minimum], ["maximum", maximum]] as const) {
      if (input.value === "") delete filters[key];
      else filters[key] = input.valueAsNumber;
    }
    this.#updateFilters(filters);
  }

  #searchAreas(input: HTMLInputElement) {
    const query = input.value.trim().toLocaleLowerCase(this.#locale);
    input.closest("details")?.querySelectorAll<HTMLLabelElement>(".area-options label")
      .forEach((label) => {
        label.hidden = !label.textContent?.trim().toLocaleLowerCase(this.#locale).includes(query);
      });
  }

  #filterGroup(facet: Facet) {
    const options = [...new Set([
      ...(this.snapshot?.summary?.options[facet] ?? []), ...(this.filters[facet] ?? []),
    ])];
    if (!options.length) return nothing;
    const selected = this.filters[facet] ?? [];
    return html`<details open><summary>${this.#t(facet)} ${selected.length || nothing}</summary>
      ${selected.length ? html`<button class="link" @click=${() => this.#clearFacet(facet)}>${this.#t("clearFilters")}</button>` : nothing}
      ${facet === "rooms" ? html`<div class="search">${icon("search")}<input type="search"
        aria-label=${this.#t("searchAreas")} placeholder=${this.#t("searchAreas")}
        @keydown=${(event: KeyboardEvent) => { if (event.key === "Enter") event.preventDefault(); }}
        @input=${(event: Event) => this.#searchAreas(event.currentTarget as HTMLInputElement)}></div>` : nothing}
      <div class=${facet === "rooms" ? "area-options" : ""}>
        ${options.map((value) => {
          const count = facet === "states" && this.preferences.indicators
            ? this.snapshot?.summary?.attention?.[value as Status] : undefined;
          return html`<label class="checkbox">
          <input type="checkbox" name=${facet} .value=${value}
            .checked=${selected.includes(value)} @change=${() => this.#toggleFilter(facet, value)}>
          ${this.#filterLabel(facet, value)}
          ${this.#countBadge(count)}
        </label>`;
        })}
      </div>
    </details>`;
  }

  #countBadge(count?: number, message: Message = "resultCount") {
    if (count == null) return nothing;
    const value = count.toLocaleString(this.#locale);
    return html`<span class="count" role="img"
      aria-label=${this.#t(message).replace("{count}", value)}>${value}</span>`;
  }

  #renderFilters(action: string) {
    const t = this.#t;
    return html`<dialog id="filters" aria-label=${t("filters")}
      @close=${(event: Event) => {
        if ((event.currentTarget as HTMLDialogElement).open) return;
        this.filtersOpen = false;
        this.#focusAfterUpdate("#open-filters");
      }}>
      ${this.#dialogHeader(t("filters"), Object.keys(this.filters).length
        ? html`<button class="link" @click=${() => this.#clearRange(true)}>${t("clearFilters")}</button>` : nothing)}
      <form @submit=${(event: Event) => event.preventDefault()}>
        <div class="dialog-body">
        ${this.#filterGroup("states")}
        ${this.#filterGroup("rooms")}
        <details open><summary>${t("range")}</summary>
          ${this.filters.minimum != null || this.filters.maximum != null
            ? html`<button type="button" class="link" @click=${() => this.#clearRange()}>${t("clearFilters")}</button>` : nothing}
          <div class="range">
          ${(["minimum", "maximum"] as const).map((field) => html`
            <label>${t(field)}<input name=${field} type="number" min="0" max="100" step="any"
              .value=${String(this.filters[field] ?? "")} @change=${this.#changeRange}></label>`)}
        </div></details>
        ${this.#filterGroup("availability")}
        ${this.preferences.advanced || FACETS.slice(3).some((key) => this.filters[key]?.length) ? html`<details>
          <summary>${t("moreFilters")}</summary>${FACETS.slice(3).map((facet) => this.#filterGroup(facet))}
        </details>` : nothing}</div>
        <footer class="controls" role="status"><button type="button" class="primary"
          ?disabled=${this.queryState === "loading"} @click=${this.#closeDialog}>${action}</button></footer>
      </form>
    </dialog>`;
  }

  #showDialog(id: string): void {
    this.renderRoot.querySelector<HTMLDialogElement>(`#${id}`)?.showModal();
  }

  async #openDetails(item: Item): Promise<void> {
    this.#hideNameTip();
    this.selected = itemKey(item);
    this.configuring = false;
    this.confirming = this.showOrigin = false;
    this.cardDraft = undefined;
    this.#infoEdit = undefined;
    this.editing = undefined;
    this.saveFailed = false;
    this.saved = undefined;
    await this.updateComplete;
    this.#showDialog("details");
  }

  async #assign(source: Source, assignment: string | null): Promise<void> {
    this.saving = true;
    this.saveFailed = false;
    try {
      await this.hass?.callWS({ type: `${DOMAIN}/assign_source`, source_id: source.id, assignment });
      this.#leaveSettings(true);
      this.#showSaved();
    } catch {
      this.saveFailed = true;
    } finally {
      this.saving = false;
    }
  }

  #openFilters(): void {
    const pane = this.renderRoot.querySelector<HTMLDialogElement>("#filters")!;
    if (pane.open) pane.close();
    else if (matchMedia("(max-width: 759px)").matches) pane.showModal();
    else pane.show();
    this.filtersOpen = pane.open;
  }

  #renderSource(source: Source, item: Item, assignment: string | null) {
    return html`<li><strong>${this.#sourceName(source)}</strong>
      <small>${this.#t(source.kind)}${source.origin ? ` · ${source.origin}` : ""}</small>
      ${source.kind === "percent" ? this.#level(source.percent, source.status) : nothing} ${this.#status(source.status)}
      ${this.configuring && this.hass?.user?.is_admin && item.device_id ? html`<button type="button" class="link"
        @click=${() => {
          this.editing = source;
          this.showOrigin = true;
          this.editorChoice = assignment !== null ? `existing:${assignment}`
            : item.unassigned.includes(source) ? "pending" : "automatic";
          this.#sourceInitial = this.editorChoice;
          this.#sourceGroupName = "";
          this.saveFailed = false;
          this.#focusAfterUpdate("#assignment-choice");
        }}>${this.#t("configure")}</button>` : nothing}</li>`;
  }

  #startCardSettings(item: Item): void {
    const customized = this.preferences.customized[itemKey(item)];
    const information = (item.information ?? []).map((row) => ({ ...row }));
    this.informationOptions = undefined;
    this.informationSearch = "";
    this.#informationState = undefined;
    this.#partialSave = false;
    this.cardDraft = {
      name: item.custom_name ?? "",
      initialName: item.custom_name ?? "",
      parts: this.#batteryRows(item).flatMap(({ assignment_id, parts, sources }) => {
        if (!parts) return [];
        const initial = { ...parts.manual };
        const known = PART_KEYS.filter((key) => initial[key] != null).length;
        return [{
          id: assignment_id, sources: sources.map(({ id }) => id), manual: initial, initial,
          mode: known === 2 ? "custom" : known === 1 ? "legacy" : "automatic",
          inputs: known === 2 ? PART_KEYS.map((key) => String(initial[key])) : undefined,
        }];
      }),
      inherit: !Array.isArray(customized),
      fields: [...(Array.isArray(customized) ? customized : this.preferences.fields)],
      information,
      original: JSON.stringify(information.map(({ id, label }) => ({ id, label }))),
    };
    this.configuring = true;
    this.showOrigin = false;
    this.saved = undefined;
    this.saveFailed = false;
    this.#focusAfterUpdate("#details h2");
  }

  #focusAfterUpdate(selector: string): void {
    void this.updateComplete.then(() => this.renderRoot.querySelector<HTMLElement>(selector)?.focus());
  }

  #exitCardSettings(): void {
    this.configuring = false;
    this.confirming = this.showOrigin = false;
    this.cardDraft = undefined;
    this.#infoEdit = undefined;
    this.editing = undefined;
    this.informationOptions = undefined;
    this.saveFailed = false;
    this.#focusAfterUpdate("#details[open] .settings");
  }

  #leaveSettings(discard = false): void {
    if (!discard && (this.saving || this.confirming)) return;
    if (!discard && this.#settingsChanged()) {
      this.#discardTrigger = this.shadowRoot?.activeElement as HTMLElement | undefined;
      this.confirming = true;
      this.#focusAfterUpdate("#keep-editing");
      return;
    }
    this.confirming = false;
    if (this.editing) {
      this.editing = undefined;
      this.saveFailed = false;
      this.#focusAfterUpdate("#battery-origin summary");
    } else this.#exitCardSettings();
  }

  #settingsChanged(): boolean {
    if (this.editing) return this.editorChoice !== this.#sourceInitial;
    const draft = this.cardDraft;
    const previous = this.preferences.customized[this.selected];
    return !!draft && (draft.name.trim() !== draft.initialName || draft.inherit !== !Array.isArray(previous)
      || (!draft.inherit && JSON.stringify(draft.fields) !== JSON.stringify(previous))
      || this.#informationFields(draft) !== draft.original || draft.parts.some(this.#partsChanged));
  }

  #informationFields(draft: CardDraft): string {
    return JSON.stringify(draft.information.map(({ id, label }) => ({ id, label: label.trim() })));
  }

  #keepEditing(): void {
    this.confirming = false;
    void this.updateComplete.then(() => this.#discardTrigger?.focus());
  }

  async #saveCardSettings(item: Item): Promise<void> {
    const draft = this.cardDraft;
    if (!draft || this.saving || !this.#canSave()) return;
    const controls = this.renderRoot.querySelector<HTMLFormElement>("#battery-parts");
    if (controls && !controls.reportValidity()) return;
    const user = this.hass?.user?.id;
    const selected = this.selected;
    this.saving = true;
    this.saveFailed = false;
    try {
      if (draft.name.trim() !== draft.initialName) {
        const name = draft.name.trim();
        await this.hass?.callWS({
          type: `${DOMAIN}/save_battery_name`, key: sharedKey(item), name, expected: draft.initialName,
        });
        draft.initialName = name;
        this.#partialSave = true;
        if (this.hass?.user?.id !== user || this.selected !== selected) return;
      }
      const fields = this.#informationFields(draft);
      if (fields !== draft.original) {
        if (!item.device_id || !this.hass?.user?.is_admin) throw new Error();
        await this.hass.callWS({
          type: `${DOMAIN}/save_information`, device_id: item.device_id, fields: JSON.parse(fields),
          expected: JSON.parse(draft.original),
        });
        draft.original = fields;
        this.#partialSave = true;
      }
      if (this.hass?.user?.id !== user || this.selected !== selected) return;
      const changes = draft.parts.filter(this.#partsChanged);
      if (changes.length) {
        if (!this.hass?.user?.is_admin) throw new Error();
        await this.hass.callWS({
          type: `${DOMAIN}/save_battery_parts`, device_id: sharedKey(item),
          changes: changes.map(({ id, sources, manual, initial }) => ({ id, sources, manual, expected: initial })),
        });
        if (this.hass?.user?.id !== user || this.selected !== selected) return;
      }
      const customized = { ...this.preferences.customized };
      if (draft.inherit) delete customized[itemKey(item)];
      else customized[itemKey(item)] = draft.fields;
      this.#setPreferences({ customized });
      this.#exitCardSettings();
      this.#showSaved();
    } catch {
      this.saveFailed = true;
    } finally { this.saving = false; }
  }

  #showSaved(): void {
    clearTimeout(this.#savedTimer);
    this.saved = this.#t("saved");
    this.#savedTimer = setTimeout(() => { this.saved = undefined; }, 3500);
  }

  #canSave(): boolean {
    return !this.#infoEdit && this.#settingsChanged() && !this.cardDraft?.parts.some(({ mode, manual }) =>
      mode === "custom" && (!manual.battery_type || !Number.isInteger(manual.battery_quantity)
        || manual.battery_quantity! < 1 || manual.battery_quantity! > 64));
  }

  async #loadInformation(item: Item): Promise<void> {
    const draft = this.cardDraft;
    this.#informationState = "loading";
    this.requestUpdate();
    try {
      const options = await this.hass?.callWS<Information[]>({
        type: `${DOMAIN}/information_options`, device_id: item.device_id,
      });
      if (this.cardDraft === draft && this.hass?.user?.is_admin) this.informationOptions = options;
    } catch {
      if (this.cardDraft === draft) this.#informationState = "error";
    } finally {
      if (this.cardDraft === draft) {
        if (this.#informationState === "loading") this.#informationState = undefined;
        this.requestUpdate();
      }
    }
  }

  #fieldList<T extends string>(labels: Record<T, string>, fields: T[],
    update: (next: T[]) => void, disabled = false, required: T[] = []) {
    const keys = Object.keys(labels) as T[];
    return [...new Set([...fields, ...keys])].filter((key) => keys.includes(key)).map((key) => {
      const index = fields.indexOf(key);
      return html`<div class="field-row" tabindex="-1" data-field=${key}><label class="checkbox">
        <input type="checkbox" ?disabled=${disabled || required.includes(key)} .checked=${index >= 0}
          @change=${() => update(index < 0 ? [...fields, key] : fields.filter((field) => field !== key))}>
        ${labels[key]}</label>${[-1, 1].map((step) => html`<button type="button" class="icon"
          ?disabled=${disabled || index < 0 || !fields[index + step]}
          aria-label=${this.#t(step < 0 ? "moveEarlier" : "moveLater") + " " + labels[key]}
          @click=${() => {
            const next = [...fields];
            [next[index], next[index + step]] = [next[index + step], next[index]];
            update(next);
            this.#focusAfterUpdate(`dialog[open] [data-field="${CSS.escape(key)}"]`);
          }}>${step < 0 ? "↑" : "↓"}</button>`)}</div>`;
    });
  }

  #infoValue(row: Information): string {
    const state = this.hass?.states?.[row.entity_id];
    if (state && this.hass?.formatEntityState) return this.hass.formatEntityState(state, row.value);
    return row.value === "unknown" || row.value === "unavailable"
      ? this.#t(row.value) : [row.value, row.unit].filter(Boolean).join(" ");
  }

  #informationRow(row: Information, update?: (label?: string) => void) {
    const t = this.#t;
    const name = row.label || row.name;
    const editing = this.#infoEdit?.id === row.id ? this.#infoEdit : undefined;
    const id = "info-" + row.id;
    const close = (save: boolean) => {
      if (save && editing) update?.(editing.value.trim());
      this.#infoEdit = undefined;
      this.requestUpdate();
      this.#focusAfterUpdate("#" + CSS.escape(id) + " button");
    };
    return html`<div class="information-row">
      <div>${editing ? html`<input id="info-edit" aria-label=${t("customName")} maxlength="60"
        placeholder=${row.name} .value=${editing.value}
        @input=${(event: Event) => { editing.value = (event.target as HTMLInputElement).value; }}
        @keydown=${(event: KeyboardEvent) => {
          if (event.key === "Enter" || event.key === "Escape") {
            event.preventDefault(); event.stopPropagation(); close(event.key === "Enter");
          }
        }}>` : html`<strong dir="auto">${name}</strong>`}
        ${row.label && row.label !== row.name ? html`<small dir="auto">${row.name}</small>` : nothing}
        <small>${this.#infoValue(row)}</small>
      </div>
      ${update ? html`<div class="information-actions">${editing ? html`
        ${this.#iconButton("normal", t("confirm"), () => close(true))}
        ${this.#iconButton("close", t("cancel"), () => close(false))}`
        : html`<span id=${id} tabindex="-1">${this.#iconButton("edit", t("editName") + " " + name, () => {
          this.#infoEdit = { id: row.id, value: row.label };
          this.requestUpdate(); this.#focusAfterUpdate("#info-edit");
        }, !!this.#infoEdit)}</span>
        ${this.#iconButton("delete", t("removeInfo") + " " + name, () => update(), !!this.#infoEdit)}`}
      </div>` : nothing}
    </div>`;
  }

  #partsChanged({ manual, initial }: PartsDraft): boolean {
    return PART_KEYS.some((key) => manual[key] !== initial[key]);
  }

  #batteryRows(item: Item) {
    return item.orphan_parts
      ? [{ assignment_id: null, parts: item.orphan_parts, sources: item.unassigned }]
      : item.sets;
  }

  #partsText(item: Item, full = false, draft?: PartsDraft[]) {
    const t = this.#t;
    const rows = this.#batteryRows(item).map(({ parts, assignment_id }, index) => {
      if (!parts) return full ? html`<small>${assignment_id ? `${assignment_id}: ` : ""}${t("unknown")}</small>` : nothing;
      const manual = draft?.find(({ id }) => id === assignment_id)?.manual ?? parts.manual;
      const type = manual.battery_type ?? parts.automatic.battery_type;
      const quantity = manual.battery_quantity ?? parts.automatic.battery_quantity;
      if (!full && type == null && quantity == null) return nothing;
      const unknown = t("unknown");
      const label = item.sets.length > 1 ? `${assignment_id ?? index + 1}: ` : "";
      const value = type != null && quantity != null ? `${quantity.toLocaleString(this.#locale)} × ${type}`
        : type != null ? type : quantity != null ? `${t("battery_quantity")}: ${quantity.toLocaleString(this.#locale)}` : unknown;
      const missing = full && (type == null) !== (quantity == null)
        ? ` · ${t(type == null ? "battery_type" : "battery_quantity")}: ${unknown}` : "";
      return html`<small>${label}${value}${missing}
        ${full && parts.ambiguous ? t("partsAmbiguous") : nothing}</small>`;
    });
    return rows.some((row) => row !== nothing) ? rows : full ? t("unknown") : nothing;
  }

  #editParts(item: Item, draft: CardDraft) {
    const t = this.#t;
    return html`<form id="battery-parts" @submit=${(event: Event) => event.preventDefault()}>
      ${draft.parts.map((row) => {
        const auto = this.#batteryRows(item).find(({ assignment_id }) => assignment_id === row.id)?.parts?.automatic;
        const update = () => {
          row.manual = row.mode === "custom" && row.inputs ? {
            battery_type: row.inputs[0].trim(),
            battery_quantity: Number(row.inputs[1]),
          } : row.mode === "legacy" ? row.initial : { battery_type: null, battery_quantity: null };
          this.requestUpdate();
        };
        return html`<fieldset><legend>${row.id || t("batteryParts")}</legend>
          <label>${t("partsMode")}<select .value=${row.mode} @change=${(event: Event) => {
            row.mode = (event.target as HTMLSelectElement).value;
            if (row.mode === "custom" && !row.inputs) {
              row.inputs = PART_KEYS.map((key) => String(row.initial[key] ?? auto?.[key] ?? ""));
            }
            update();
          }}>
            ${row.mode === "legacy" ? html`<option value="legacy" selected disabled>${t("legacyParts")}</option>` : nothing}
            <option value="automatic">${t("automaticMode")}</option>
            <option value="custom">${t("customMode")}</option>
          </select></label>
          ${row.mode === "custom" ? html`<div class="range">${PART_KEYS.map((key, index) => html`
            <label>${t(key)}<input required maxlength="48" min="1" max="64"
              type=${index ? "number" : "text"} .value=${row.inputs?.[index] ?? ""}
              @input=${(event: Event) => {
                if (row.inputs) row.inputs[index] = (event.target as HTMLInputElement).value;
                update();
              }}></label>
          `)}</div>` : row.mode === "automatic" ? html`<div class="range">${PART_KEYS.map((key) =>
            html`<div><small>${t(key)}</small>${auto?.[key]?.toLocaleString(this.#locale) ?? t("unknown")}</div>`
          )}</div>` : nothing}
        </fieldset>`;
      })}
    </form>`;
  }

  #cardFieldLabels() {
    return { level: this.#t("level"), status: this.#t("status"), room: this.#t("room"),
      batteryParts: this.#t("batteryParts") };
  }

  #renderCardSettings(item: Item, draft: CardDraft) {
    const t = this.#t;
    const update = (patch: Partial<CardDraft>) => this.cardDraft = { ...draft, ...patch };
    const visible = new Map((item.information ?? []).map((row) => [row.id, row]));
    const original = new Set((JSON.parse(draft.original) as Information[]).map((row) => row.id));
    const information = draft.information.filter((row) =>
      original.has(row.id) ? visible.has(row.id) : this.hass?.user?.is_admin);
    const previewRows = information.map((row) => ({ ...(visible.get(row.id) ?? row), label: row.label }));
    const labels = {
      ...this.#cardFieldLabels(),
      ...Object.fromEntries(previewRows.map((row) => [row.id, row.label || row.name])),
    };
    const canAdd = this.hass?.user?.is_admin && !!item.device_id;
    const options = this.informationOptions?.filter((row) =>
      !draft.information.some(({ id }) => id === row.id) &&
      row.name.toLocaleLowerCase(this.#locale).includes(this.informationSearch?.trim().toLocaleLowerCase(this.#locale) ?? ""));
    const ambiguous = item.device_id && item.unassigned.length;
    return html`${this.hass?.user?.is_admin ? html`
      <label>${t("customName")}<input maxlength="60" placeholder=${item.original_name ?? ""}
        .value=${draft.name} @input=${(event: Event) => {
          draft.name = (event.target as HTMLInputElement).value; this.requestUpdate();
        }}></label>
      <small>${t("localNameOnly")}</small>
      ${draft.parts.length ? this.#editParts(item, draft) : nothing}` : nothing}<h3>${t("customizeCard")}</h3>
      <label class="checkbox preference-switch"><span>${t("useDefaults")}</span>
        <input type="checkbox" role="switch" .checked=${draft.inherit}
          @change=${() => update({ inherit: !draft.inherit })}></label>
      ${draft.inherit ? html`<small>${this.preferences.fields.map((key) => labels[key as keyof typeof labels]).filter(Boolean).join(" · ") || t("none")}</small>`
        : this.#fieldList(labels, draft.fields, (fields) => update({ fields }))}
      ${canAdd || information.length ? html`<h3>${t("additionalInfo")}</h3>`
        : html`<p><small>${t(item.device_id ? "informationAdmin" : "informationUnlinked")}</small></p>`}
      ${previewRows.map((row) => this.#informationRow(row, canAdd ? (label) => {
        update({ information: label === undefined ? draft.information.filter(({ id }) => id !== row.id)
          : draft.information.map((field) => field.id === row.id ? { ...field, label } : field),
          fields: label === undefined ? draft.fields.filter((key) => key !== row.id) : draft.fields });
      } : undefined))}
      ${canAdd ? options ? html`<div class="information-picker">
        <label>${t("addInfo")}<span class="search">${icon("search")}<input type="search" .value=${this.informationSearch ?? ""}
          placeholder=${t("searchInfo")}
          @input=${(event: Event) => this.informationSearch = (event.target as HTMLInputElement).value}></span></label>
        ${options.length ? html`<div class="area-options">${options.map((row) => html`
          <button type="button" class="link" ?disabled=${draft.information.length >= 16} @click=${() => update({
            information: [...draft.information, { ...row }],
          })}><span>${row.name}<small>${this.#infoValue(row)}</small></span><span aria-hidden="true">+</span></button>`)}</div>`
          : html`<p>${t(this.informationSearch?.trim() ? "noInformationResults" : "noInformationOptions")}</p>`}</div>`
        : html`${this.#informationState === "error" ? html`<p role="alert">${t("informationLoadError")}</p>` : nothing}
          <button type="button" ?disabled=${this.#informationState === "loading"}
            @click=${() => void this.#loadInformation(item)}>${t(this.#informationState === "loading" ? "loading" : "addInfo")}</button>`
        : nothing}
      <h3>${t("preview")}</h3>
      ${this.#card({ ...item, name: draft.name.trim() || item.original_name || null, information: previewRows },
        draft.inherit ? this.preferences.fields : draft.fields, true, draft.parts)}
      ${ambiguous ? html`<p>${t("ambiguousReading")}</p>
        ${canAdd && !this.showOrigin ? html`<button type="button"
          @click=${() => {
            this.showOrigin = true;
            this.#focusAfterUpdate("#battery-origin summary");
          }}>${t("reviewAssociation")}</button>` : nothing}` : nothing}
      ${this.preferences.advanced || this.showOrigin ? html`<details id="battery-origin" ?open=${this.showOrigin}>
        <summary>${t("batteryOrigin")}</summary><p>${t("originHelp")}</p>${this.#renderReadings(item)}
      </details>` : nothing}`;
  }

  #renderDetails(item: Item | undefined) {
    const t = this.#t;
    const source = item && this.editing
      ? [...item.unassigned, ...item.sets.flatMap((set) => set.sources)].find(
          (candidate) => candidate.id === this.editing?.id,
        ) : undefined;
    const groups = [...new Set(item?.sets.flatMap(
      (set) => set.assignment_id ? [set.assignment_id] : [],
    ) ?? [])];
    return html`<dialog id="details" aria-label=${item ? this.#itemTitle(item) : t("details")}
      aria-busy=${this.saving} @cancel=${(event: Event) => {
        if (this.saving || this.configuring) {
          event.preventDefault();
          if (this.confirming) this.#keepEditing();
          else this.#leaveSettings();
        }
      }} @close=${() => this.#exitCardSettings()}>
      ${this.#dialogHeader(item ? this.#itemTitle(item) : t("details"),
        item && !this.configuring ? this.#iconButton("settings", t("configureDevice"),
          () => this.#startCardSettings(item)) : nothing,
        this.configuring ? this.editing ? "backToSettings" : "back" : undefined,
        this.configuring ? t(this.editing ? "configure" : item?.device_id ? "configureDevice" : "configureBattery") : undefined,
        item && (this.cardDraft?.name.trim() ?? item.custom_name) &&
          (this.cardDraft?.name.trim() ?? item.custom_name) !== item.original_name ? item.original_name : undefined)}
      <div class="dialog-body" ?inert=${this.saving || this.confirming}>
      ${item ? html`
        <p class="meta">${this.#area(item)}</p>
        ${source && this.hass?.user?.is_admin && item.device_id ? html`
          <form id="source-editor" @submit=${(event: SubmitEvent) => {
            event.preventDefault();
            const data = new FormData(event.currentTarget as HTMLFormElement);
            const choice = String(data.get("choice"));
            const name = choice === "new" ? String(data.get("name")).trim() : "";
            if (choice === "new" && !name) return;
            void this.#assign(source, choice === "new" ? name : choice.startsWith("existing:")
              ? choice.slice("existing:".length) : choice === "pending" ? "" : null);
          }}>
            <h3>${t("configure")} · ${this.#sourceName(source)}</h3>
            <label>${t("assignment")}<select id="assignment-choice" name="choice"
              @change=${(event: Event) => this.editorChoice = (event.target as HTMLSelectElement).value}>
              <option value="automatic" ?selected=${this.editorChoice === "automatic"}>${t("reset")}</option>
              <option value="pending" ?selected=${this.editorChoice === "pending"}>${t("pending")}</option>
              ${groups.map((name) => html`<option value=${`existing:${name}`} ?selected=${this.editorChoice === `existing:${name}`}>${name}</option>`)}
              <option value="new" ?selected=${this.editorChoice === "new"}>${t("createSet")}</option>
            </select></label>
            ${this.editorChoice === "new" ? html`
              <label>${t("assignment")}<input name="name" maxlength="48" required .value=${this.#sourceGroupName}
                @input=${(event: Event) => { this.#sourceGroupName = (event.target as HTMLInputElement).value; this.requestUpdate(); }}></label>`
              : nothing}

          </form>` : html`
          ${this.configuring && this.cardDraft ? this.#renderCardSettings(item, this.cardDraft) : html`
            <div class="detail-level">${this.#level(item.level, item.status)} ${this.#statusFor(item)}</div>
            <section class="battery-parts"><h3>${t("batteryParts")}</h3>${this.#partsText(item, true)}</section>
            ${item.information?.map((row) => this.#informationRow(row))}
            ${item.device_id && item.unassigned.length ? html`<p>${t("ambiguousReading")}</p>` : nothing}
            ${this.preferences.advanced
              ? html`<details><summary>${t("reading")}</summary>${this.#renderReadings(item)}</details>` : nothing}
          `}
        `}
      ` : nothing}
      <div role="status" class=${this.saved ? "saved" : ""}>${this.saved ?? nothing}</div>
      ${this.saveFailed ? html`<p role="alert">${t(this.#partialSave ? "partialSave" : "saveError")}</p>` : nothing}
      </div><footer class="controls">
        ${this.confirming ? html`<p role="status">${t("discardQuestion")}</p>
          <button id="keep-editing" type="button" @click=${() => this.#keepEditing()}>${t("keepEditing")}</button>
          <button type="button" @click=${() => this.#leaveSettings(true)}>${t("discardChanges")}</button>`
          : source && this.hass?.user?.is_admin && item?.device_id ? html`<button type="button" ?disabled=${this.saving}
            @click=${() => this.#leaveSettings(true)}>${t("cancel")}</button>
          <button class="primary" form="source-editor" ?disabled=${this.saving || !this.#settingsChanged() || (this.editorChoice === "new" && !this.#sourceGroupName.trim())}>${t("save")}</button>` :
          item && this.cardDraft ? html`<button type="button" ?disabled=${this.saving}
            @click=${() => this.#exitCardSettings()}>${t("cancel")}</button>
            <button type="button" class="primary" ?disabled=${this.saving || !this.#canSave()}
              @click=${() => void this.#saveCardSettings(item)}>${t("save")}</button>` : this.#closeButton()}
      </footer>
    </dialog>`;
  }

  #closeButton() {
    return html`<button type="button" @click=${() => this.#closeDialog()}>${this.#t("close")}</button>`;
  }

  #renderReadings(item: Item) {
    return [...item.sets, { assignment_id: "", sources: item.unassigned }]
      .filter(({ sources }) => sources.length)
      .map(({ assignment_id, sources }) => html`
        ${assignment_id !== null ? html`<h4>${assignment_id || this.#t("unassigned")}</h4>` : nothing}
        <ul class="sources">${sources.map((row) => this.#renderSource(row, item, assignment_id || null))}</ul>`);
  }

  #renderPreferences() {
    const t = this.#t;
    return html`<dialog id="presentation" aria-label=${t("presentation")}>
      ${this.#dialogHeader(t("presentation"))}
      <div class="dialog-body">${(["fullNames", "dense", "indicators", "advanced"] as const).map((field) => html`<label class="checkbox preference-switch"><span>${t(field)}</span>
        <input type="checkbox" role="switch"
          aria-describedby=${field === "advanced" ? "advanced-help" : nothing} .checked=${this.preferences[field]} @change=${(event: Event) =>
          this.#setPreferences({ [field]: (event.target as HTMLInputElement).checked })}>
        </label>`)}
      <small id="advanced-help">${t("advancedHelp")}</small>
      <fieldset><legend>${t("cardFields")}</legend>
        ${this.#fieldList(this.#cardFieldLabels(),
          this.preferences.fields, (fields) => this.#setPreferences({ fields }))}
      </fieldset>
      <fieldset><legend>${t("columns")}</legend>
        ${this.#fieldList({ device: t("device"), room: t("room"), level: t("level"),
          status: t("status") }, this.preferences.columns, (columns) => this.#setPreferences({ columns }),
          false, ["device", "status"])}
      </fieldset></div>
      <footer class="controls">${this.#closeButton()}</footer>
    </dialog>`;
  }

  #cell(item: Item, column: Column) {
    switch (column) {
      case "device": return html`<th scope="row"><button class="link" data-name-tip=${this.#area(item)} aria-haspopup="dialog"
        @click=${() => void this.#openDetails(item)}><span class="name" dir="auto">${this.#itemTitle(item)}</span></button>
        ${item.duplicate_area !== undefined && !this.preferences.columns.includes("room") ? html`<small>${this.#area(item)}</small>` : nothing}
        ${item.name_context ? html`<small dir="auto">${item.name_context}</small>` : nothing}</th>`;
      case "room": return html`<td>${this.#area(item)}</td>`;
      case "level": return html`<td>${this.#level(item.level, item.status)}</td>`;
      case "status": return html`<td>${this.#statusFor(item)}</td>`;
    }
  }

  #clearFacet(facet: Facet): void {
    const filters = { ...this.filters };
    delete filters[facet];
    this.#updateFilters(filters);
  }

  #toggleFilter(facet: Facet, value: string): void {
    const old = this.filters[facet] ?? [];
    const next = old.includes(value) ? old.filter((key) => key !== value) : [...old, value];
    if (next.length) this.#updateFilters({ ...this.filters, [facet]: next });
    else this.#clearFacet(facet);
  }

  #menu(id: string, label: string, options: TemplateResult[], glyph?: keyof typeof GLYPHS) {
    return html`<button type="button" class="icon" popovertarget=${id} aria-label=${label}>
      ${glyph ? icon(glyph) : html`${label} ${icon("chevron")}`}</button>
      <div id=${id} class="menu" popover>${options}</div>`;
  }

  #menuOption(id: string, label: string, active: boolean, action: () => void, disabled = false, glyph?: keyof typeof GLYPHS, descending?: boolean) {
    return html`<button type="button" popovertarget=${id} popovertargetaction="hide"
      ?data-descending=${descending} aria-description=${descending === undefined ? nothing : this.#t(descending ? "reverse" : "ascending")}
      aria-pressed=${active} ?autofocus=${glyph && active} ?disabled=${disabled} @click=${() => { action(); this.#focusAfterUpdate(`[popovertarget=${id}]`); }}>${glyph ? icon(glyph) : nothing}${label}${descending === undefined ? nothing : icon("back")}</button>`;
  }

  #expandGroups(open: boolean): void {
    this.renderRoot.querySelectorAll<HTMLDetailsElement>(".inventory details").forEach((group) => group.open = open);
  }

  #groupLabel(key: string, item: Item): string {
    if (this.preferences.grouping === "room") return this.#area(item);
    if (this.preferences.grouping === "status") return this.#t(item.status);
    if (key === "noLevel") return this.#t("noLevel");
    const lower = ({ "20": 0, "50": 20, "80": 50, "100": 80 }[key] ?? 0);
    return this.#t(lower ? "levelBandAbove" : "levelBand")
      .replace("{low}", this.#formatPercent(lower)).replace("{high}", this.#formatPercent(Number(key)));
  }

  #card(item: Item, fields = this.preferences.customized[itemKey(item)] ?? this.preferences.fields, preview = false, parts?: PartsDraft[]) {
    const t = this.#t;
    const status = item.status;
    const glyph = this.#batteryGlyph(status, item.level != null);
    const percent = item.level == null ? t(status) : this.#formatPercent(item.level);
    const showArea = item.duplicate_area !== undefined && this.preferences.grouping !== "room";
    const body = html`${icon(glyph, item.level ?? undefined, item.level == null && glyph === "battery" ? status : undefined)}<span class="card-body">
      <strong class="name" dir="auto">${this.#itemTitle(item)}</strong>
      ${showArea && !fields.includes("room") ? html`<small>${this.#area(item)}</small>` : nothing}
      ${item.name_context ? html`<small dir="auto">${item.name_context}</small>` : nothing}
      ${fields.map((key) => {
        if (key === "batteryParts") return this.#partsText(item, false, parts);
        if (key === "level") return html`<span>${percent} </span>`;
        if (key === "status") return item.level == null && fields.includes("level") ? nothing : html`<small>${t(status)}</small>`;
        if (key === "room") return this.preferences.grouping === "room" ? nothing : html`<small>${this.#area(item)}</small>`;
        const row = item.information?.find(({ id }) => key === id);
        return row ? html`<small>${row.label || row.name} · ${this.#infoValue(row)}</small>` : nothing;
      })}
      ${status !== "normal" && !fields.includes("status") && (item.level != null || !fields.includes("level"))
        ? html`<small>${t(status)}</small>` : nothing}
      ${item.availability === "partial" ? html`<small>${t("partial")}</small>` : nothing}
      </span>`;
    return preview ? html`<div class="card status" data-status=${status}>${body}</div>`
      : html`<button class="card status" data-status=${status} data-name-tip=${this.#area(item)}
        aria-haspopup="dialog" @click=${() => void this.#openDetails(item)}>${body}</button>`;
  }

  #hideNameTip(): void {
    clearTimeout(this.#tipTimer);
    this.renderRoot.querySelector<HTMLElement>("#name-tip:popover-open")?.hidePopover();
    this.#tipTarget = undefined;
  }

  #showNameTip(event: Event): void {
    const button = (event.target as HTMLElement).closest<HTMLElement>("[data-name-tip]");
    if (!button || button === this.#tipTarget ||
        (event.type === "focusin" && !button.matches(":focus-visible")) ||
        (event instanceof PointerEvent && event.pointerType !== "mouse")) return;
    const name = button.querySelector<HTMLElement>(".name");
    this.#hideNameTip();
    if (!name || name.scrollWidth <= name.clientWidth + 1) return;
    const tip = this.renderRoot.querySelector<HTMLElement>("#name-tip");
    if (!tip) return;
    this.#tipTarget = button;
    tip.textContent = `${name.textContent} · ${button.dataset.nameTip}`;
    tip.showPopover();
    const rect = button.getBoundingClientRect();
    tip.style.left = `${Math.max(8, Math.min(rect.left, innerWidth - tip.offsetWidth - 8))}px`;
    tip.style.top = `${Math.max(8, rect.bottom + tip.offsetHeight > innerHeight - 8
      ? rect.top - tip.offsetHeight : rect.bottom)}px`;
  }

  #leaveNameTip(): void {
    clearTimeout(this.#tipTimer);
    this.#tipTimer = setTimeout(() => {
      if (!this.#tipTarget?.matches(":hover,:focus-visible") &&
          !this.renderRoot.querySelector("#name-tip:hover")) this.#hideNameTip();
    }, 140);
  }

  protected override render() {
    const t = this.#t;
    const preferences = this.preferences;
    if (!this.#messages || this.#messageLanguage !== this.#locale) {
      return this.#translationError && this.#messageLanguage === this.#locale
        ? html`<p role="alert">Translations unavailable / Traducciones no disponibles</p>
            <button type="button" @click=${() => this.#readMessages()}>Retry / Reintentar</button>`
        : html`<progress aria-label="Loading / Cargando"></progress>`;
    }
    const rtl = /^(Arab|Hebr|Thaa|Nkoo|Adlm|Syrc|Rohg)$/.test(new Intl.Locale(this.#locale).maximize().script ?? "");
    const items = this.snapshot?.items ?? [];
    const rooms = new Map<string, Item[]>();
    for (const item of items) {
      const key = item.group ?? "";
      const group = rooms.get(key);
      if (group) group.push(item);
      else rooms.set(key, [item]);
    }
    const selected = items.find((item) => itemKey(item) === this.selected);
    const total = this.snapshot?.total ?? 0;
    const number = new Intl.NumberFormat(this.#locale);
    const plural = new Intl.PluralRules(this.#locale).select(total);
    const count = (this.#messages[`count_${plural}`] ?? this.#messages.count_other)
      .replace("{count}", number.format(total));
    const active = FACETS.reduce((sum, facet) => sum + (this.filters[facet]?.length ?? 0), 0) +
      Number(this.filters.minimum != null || this.filters.maximum != null);
    const summary = this.snapshot?.summary;
    const inventory = summary?.inventory ?? total;
    const { grouping, view, columns } = preferences;
    const feedback = this.queryState ? t(this.queryState)
      : this.snapshot?.available ? "" : t("offline");

    return html`
      <main @pointerover=${this.#showNameTip} @pointerout=${this.#leaveNameTip}
        @focusin=${this.#showNameTip} @focusout=${this.#leaveNameTip}
        @keydown=${(event: KeyboardEvent) => {
          if (event.key !== "Escape") return;
          this.#hideNameTip();
          const menu = this.renderRoot.querySelector(".menu:popover-open");
          if (menu) this.#focusAfterUpdate(`[popovertarget=${menu.id}]`);
        }}
        lang=${this.#locale} dir=${rtl ? "rtl" : "ltr"} class=${[preferences.dense ? "dense" : "", preferences.fullNames ? "" : "compact"].join(" ")}>
        <div class="inventory-header">
          <header class="controls heading">
            ${this.narrow ? html`<a href="/">${t("home")}</a>` : nothing}
            <h1>${t("title")}</h1>
            ${this.#iconButton("settings", t("presentation"), () => this.#showDialog("presentation"))}
            ${this.#menu("views", t("view"), (["cards", "table"] as const).map((option) =>
              this.#menuOption("views", t(option), view === option,
                () => this.#setPreferences({ view: option }), false, option)), "more")}
          </header>
        <header class="controls top">
          <div class="search">${icon("search")}<input type="search" maxlength="128"
            aria-label=${t("search")} placeholder=${feedback || t(total === 1 ? "searchOne" : "searchResults").replace("{count}", number.format(total))} .value=${this.searchDraft}
            @input=${(event: Event) => this.#setSearch((event.target as HTMLInputElement).value)}>
            ${this.searchDraft ? this.#iconButton("close", t("clearSearch"), () => {
              this.#setSearch("", true);
              this.renderRoot.querySelector<HTMLInputElement>("input[type=search]")?.focus();
            }) : nothing}
          </div>
          <div class="controls toolbar-actions">
          <button id="open-filters" type="button" class="icon" ?data-active=${active} aria-controls="filters" aria-expanded=${!!this.filtersOpen}
            @click=${this.#openFilters}>
            ${icon("filters")}${t("filters")}${this.#countBadge(active || undefined, "activeFilters")}</button>
          ${this.#menu("groups", grouping === "none" ? t("groupCards")
            : t("groupCriterion").replace("{criterion}", t(grouping)), [
            ...GROUPINGS.map((option) => this.#menuOption("groups", t(option === "none" ? "noGrouping" : option),
              grouping === option, () => this.#setPreferences({ grouping: option }))),
            html`<hr>`,
            ...[false, true].map((open) => this.#menuOption("groups", t(open ? "expandAll" : "collapseAll"),
              false, () => this.#expandGroups(open), grouping === "none", open ? "expand" : "collapse")),
          ])}
          ${this.#menu("sorting", t("sortCriterion").replace("{criterion}", t(this.#orderBy)),
            COLUMNS.map((column) => this.#menuOption("sorting", t(column),
              this.#orderBy === column, () => this.#setOrder(column), false, undefined,
              this.#orderBy === column ? this.#descending : undefined)))}
          </div>
        </header>
        </div>
        <div class="layout">${this.#renderFilters(feedback || t("showResults").replace("{count}", number.format(total)))}<section class="inventory">
        <p class="summary" role="status" ?data-count=${!feedback && total > 0}>${feedback || (!inventory ? t("noInventory") : !total ? t(active ? "empty" : "emptySearch")
            : total === inventory ? count : `${count} ${t("ofTotal").replace("{total}", number.format(inventory))}`)}</p>
        ${view === "cards" ? grouping === "none" ? html`
          <div class="grid">${items.map((item) => this.#card(item))}</div>` : html`
          <div class="areas">${[...rooms].map(([key, group]) => html`<details class="area" open>
            <summary><span><span>${this.#groupLabel(key, group[0])}</span>${this.#countBadge(summary?.groups?.[key])}</span></summary>
            <div class="grid">${group.map((item) => this.#card(item))}</div></details>`)}</div>` : items.length ? html`
          <div class="table" @click=${(event: MouseEvent) => {
            const target = event.target as Element;
            if (target.closest("button,a,input,select,textarea,summary") || getSelection()?.type === "Range") return;
            const button = target.closest("tr")?.querySelector("button");
            button?.focus();
            button?.click();
          }}><table>
            <thead><tr>${columns.map((column) => html`
              <th scope="col" aria-sort=${this.#orderBy === column
                ? this.#descending ? "descending" : "ascending" : nothing}>
                <button class="link" @click=${() => this.#setOrder(column)}>
                  ${t(column)}${this.#orderBy === column ? icon("back") : nothing}
                </button></th>`)}</tr></thead>
            ${[...rooms].map(([key, group]) => html`<tbody>
              ${grouping === "none" ? nothing : html`
                <tr><th colspan=${columns.length}><details open>
                  <summary><span><span>${this.#groupLabel(key, group[0])}</span>${this.#countBadge(summary?.groups?.[key])}</span></summary>
                </details></th></tr>`}
              ${group.map((item) => html`<tr>${columns.map((column) => this.#cell(item, column))}</tr>`)}
            </tbody>`)}
          </table></div>` : nothing}
        ${this.offset || this.snapshot?.next_offset != null ? html`
          <nav class="controls" aria-label=${t("pagination")}>
            <button ?disabled=${this.offset === 0} @click=${() => this.go(-LIMIT)}>${t("previous")}</button>
            <button ?disabled=${this.snapshot?.next_offset == null} @click=${() => this.go(LIMIT)}>${t("next")}</button>
          </nav>` : nothing}
        </section></div>
        <div id="name-tip" popover="manual" aria-hidden="true"></div>
        ${this.#renderPreferences()}${this.#renderDetails(selected)}
      </main>`;
  }
}

if (!customElements.get("device-battery-manager-panel")) {
  customElements.define("device-battery-manager-panel", DeviceBatteryPanel);
}
