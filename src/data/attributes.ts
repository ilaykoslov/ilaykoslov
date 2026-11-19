export type AttributeKey = "STR" | "INT" | "AGI" | "CHA" | "FAI" | "CON";

export const ATTRIBUTES: Record<AttributeKey, { name: string; emoji: string; desc: string }> = {
  STR: { name: "Güç", emoji: "🦾", desc: "Yakın hasar, ağır zırh, yük taşıma" },
  INT: { name: "Zekâ", emoji: "🧠", desc: "Medrese, strateji, dil, ticaret, zanaat" },
  AGI: { name: "Çeviklik", emoji: "⚡", desc: "İsabet, kaçma, inisiyatif, uzak hasar" },
  CHA: { name: "Karizma", emoji: "🗣️", desc: "NPC sadakati, ikna, liderlik, flört" },
  FAI: { name: "İman", emoji: "🙏", desc: "Ruhsal direnç, derviş/ulema, sezgi" },
  CON: { name: "Dayanıklılık", emoji: "🫀", desc: "Can, hastalık/açlık direnci, panik kontrolü" },
};

export const ATTRIBUTE_KEYS: AttributeKey[] = ["STR", "INT", "AGI", "CHA", "FAI", "CON"];

export function calculateModifier(value: number): number {
  return Math.floor((value - 10) / 2);
}

export const BASE_ATTRIBUTES = 10;
export const FREE_POINTS = 10;
export const MAX_AT_START = 18;
export const ATTRIBUTE_CAPS: Record<AttributeKey, number> = {
  STR: 30,
  INT: 30,
  AGI: 25,
  CHA: 30,
  FAI: 30,
  CON: 30,
};

export function getAttributeTotal(attrs: Record<AttributeKey, number>): number {
  return ATTRIBUTE_KEYS.reduce((sum, k) => sum + attrs[k], 0);
}

export function validateAttributes(attrs: Record<AttributeKey, number>): { valid: boolean; errors: string[] } {
  const errors: string[] = [];
  const total = getAttributeTotal(attrs);
  const expectedTotal = BASE_ATTRIBUTES * 6 + FREE_POINTS;

  if (total !== expectedTotal) {
    errors.push(`Toplam nitelik ${total}, olması gereken ${expectedTotal} (taban 60 + 10 serbest)`);
  }

  for (const key of ATTRIBUTE_KEYS) {
    const val = attrs[key];
    if (val < BASE_ATTRIBUTES) {
      errors.push(`${ATTRIBUTES[key].name} ${BASE_ATTRIBUTES}'den küçük olamaz`);
    }
    if (val > MAX_AT_START) {
      errors.push(`${ATTRIBUTES[key].name} başlangıçta ${MAX_AT_START}'den büyük olamaz`);
    }
    if (val > ATTRIBUTE_CAPS[key]) {
      errors.push(`${ATTRIBUTES[key].name} üst sınır ${ATTRIBUTE_CAPS[key]}`);
    }
  }

  return { valid: errors.length === 0, errors };
}