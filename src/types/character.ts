import type { AttributeKey } from "../data/attributes.js";
import type { Origin } from "../data/origins.js";
import type { Religion } from "../data/religions.js";
import type { FamilyBackground } from "../data/backgrounds.js";
import type { Education } from "../data/backgrounds.js";
import type { Trauma } from "../data/backgrounds.js";
import type { PersonalityTrait } from "../data/personality.js";
import type { LifeGoal } from "../data/personality.js";

export interface Money {
  gold: number;    // 🥇 Altın (Dinar)
  silver: number;  // 🥈 Gümüş (Dirhem)
  copper: number;  // 🥉 Bakır (Fels)
}

export interface StatusBars {
  hp: number;           // ❤️ Can 0-100
  hunger: number;       // 🍽️ Açlık 0-100
  thirst: number;       // 💧 Susuzluk 0-100
  fatigue: number;      // 😴 Yorgunluk 0-100
  cleanliness: number;  // 🧼 Temizlik 0-100
  social: number;       // 👥 Sosyal 0-100
  mood: number;         // 😊 Keyif 0-100
  balance: number;      // ⚖️ Denge 0-130
  faith: number;        // 🙏 İman 0-100
  fear: number;         // 😨 Korku 0-100
}

export interface Reputation {
  public: number;   // 👥 Halk
  court: number;    // 🏰 Saray
  guild: number;    // 🔨 Lonca
  tribe: number;    // 🏹 Boy/Ocak
}

export interface PowerChannels {
  army: number;     // ⚔️ Ordu
  trade: number;    // 💰 Ticaret
  religion: number; // 🕌 Din
  knowledge: number; // 📚 İlim
  court: number;    // 🏰 Saray
}

export interface Skills {
  [skillName: string]: number; // 0-5
}

export interface Moodlet {
  id: string;
  name: string;
  modifier: number; // -3 to +2
  duration: number; // hours remaining
  source: string;
}

export interface ActiveQuest {
  id: string;
  name: string;
  type: "main" | "side" | "daily" | "hidden";
  progress: number;
  target: number;
  reward: string;
  expiresAt?: number; // timestamp
}

export interface Character {
  // Meta
  id: string;
  version: number;
  createdAt: number;
  updatedAt: number;
  playtime: number; // seconds

  // Identity
  name: string;
  origin: Origin;
  religion: Religion;
  family: FamilyBackground;
  education: Education;
  trauma: Trauma;

  // Attributes (base + modifiers)
  baseAttributes: Record<AttributeKey, number>;
  attributeModifiers: Record<AttributeKey, number>; // from gear, buffs, etc.

  // Personality & Goals
  personality: PersonalityTrait[];
  lifeGoal: LifeGoal;

  // Resources
  money: Money;
  inventory: InventoryItem[];

  // State
  status: StatusBars;
  reputation: Reputation;
  power: PowerChannels;
  skills: Skills;
  moodlets: Moodlet[];
  activeQuests: ActiveQuest[];

  // Progression
  level: number;
  xp: number;
  xpToNext: number;
  classId?: string; // chosen at level 10
  subclassId?: string; // chosen at level 20

  // World state
  currentLocation: string; // location id
  currentTime: number; // world timestamp (hours since start)
  dayCount: number;

  // History
  killCount: number;
  questsCompleted: number;
  goldEarnedTotal: number;
  goldSpentTotal: number;
  notes: string[]; // player notes
}

export interface InventoryItem {
  id: string;
  name: string;
  type: "weapon" | "armor" | "shield" | "helmet" | "accessory" | "consumable" | "material" | "tool" | "book" | "quest" | "currency" | "other";
  quantity: number;
  quality: "kaba" | "normal" | "iyi" | "usta" | "efsanevi";
  durability: number; // 0-100
  maxDurability: number;
  provenance: {
    makerId?: string;
    origin: string;
    year: number;
    masterwork: boolean;
    ownerHistory: string[];
  };
  effects: Record<string, number>; // attribute mods, skill bonuses, etc.
  equipped: boolean;
  value: Money; // base value
}

export type Difficulty = "kolay" | "normal" | "zor" | "extreme";

export interface GameSettings {
  difficulty: Difficulty;
  permadeath: boolean;
  autosave: boolean;
  autosaveInterval: number; // minutes
  showDC: boolean;
  showRolls: boolean;
  compactMode: boolean;
}

export const DEFAULT_STATUS: StatusBars = {
  hp: 100,
  hunger: 20,
  thirst: 15,
  fatigue: 10,
  cleanliness: 80,
  social: 50,
  mood: 60,
  balance: 100,
  faith: 50,
  fear: 10,
};

export const DEFAULT_REPUTATION: Reputation = {
  public: 0,
  court: 0,
  guild: 0,
  tribe: 0,
};

export const DEFAULT_POWER: PowerChannels = {
  army: 0,
  trade: 0,
  religion: 0,
  knowledge: 0,
  court: 0,
};

export function moneyToCopper(m: Money): number {
  return m.gold * 100 + m.silver * 10 + m.copper;
}

export function copperToMoney(copper: number): Money {
  const gold = Math.floor(copper / 100);
  copper %= 100;
  const silver = Math.floor(copper / 10);
  copper %= 10;
  return { gold, silver, copper };
}

export function formatMoney(m: Money): string {
  const parts: string[] = [];
  if (m.gold > 0) parts.push(`${m.gold}🥇`);
  if (m.silver > 0) parts.push(`${m.silver}🥈`);
  if (m.copper > 0 || parts.length === 0) parts.push(`${m.copper}🥉`);
  const total = moneyToCopper(m);
  return `${parts.join(" ")} (${total}🥉)`;
}

export function addMoney(a: Money, b: Money): Money {
  return copperToMoney(moneyToCopper(a) + moneyToCopper(b));
}

export function subtractMoney(a: Money, b: Money): Money {
  return copperToMoney(Math.max(0, moneyToCopper(a) - moneyToCopper(b)));
}

export function canAfford(has: Money, cost: Money): boolean {
  return moneyToCopper(has) >= moneyToCopper(cost);
}

export function getEffectiveAttributes(char: Character): Record<AttributeKey, number> {
  const result: Record<AttributeKey, number> = {} as Record<AttributeKey, number>;
  for (const key of ["STR", "INT", "AGI", "CHA", "FAI", "CON"] as AttributeKey[]) {
    result[key] = char.baseAttributes[key] + (char.attributeModifiers[key] || 0);
  }
  return result;
}