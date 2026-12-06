import type english from "../../custom_components/device_battery_manager/www/locales/en.json";

export type Message = keyof typeof english;
export type Messages = Record<Message, string> & Partial<Record<`count_${Intl.LDMLPluralRule}`, string>>;

const requests = new Map<string, Promise<Messages | undefined>>();

export function languageTag(value?: string): string {
  if (!value || !/^[a-z]{2,8}(?:[-_][a-z0-9]{1,8}){0,5}$/i.test(value)) return "en";
  try {
    return Intl.getCanonicalLocales(value.replaceAll("_", "-"))[0];
  } catch {
    return "en";
  }
}

function fetchMessages(language: string): Promise<Messages | undefined> {
  const cached = requests.get(language);
  if (cached) return cached;
  const resource = `./locales/${language.toLowerCase()}.json`;
  const request = fetch(new URL(resource, import.meta.url), {
    cache: "no-cache",
  }).then(async (response) => {
    if (response.status === 404) return undefined;
    if (!response.ok) throw new Error("Cannot load translations");
    const messages: unknown = await response.json();
    if (!messages || typeof messages !== "object" || !("count_other" in messages)) {
      throw new Error("Invalid translations");
    }
    return messages as Messages;
  }).catch((error: unknown) => {
    requests.delete(language);
    throw error;
  });
  requests.set(language, request);
  return request;
}

export async function loadMessages(language: string): Promise<Messages> {
  const candidates = new Set([language, language.split("-")[0], "en"]);
  for (const candidate of candidates) {
    const messages = await fetchMessages(candidate);
    if (messages) return messages;
  }
  throw new Error("Missing English translations");
}
