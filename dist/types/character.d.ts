import type { AttributeKey } from "../data/attributes.js";
import type { Origin } from "../data/origins.js";
import type { Religion } from "../data/religions.js";
import type { FamilyBackground } from "../data/backgrounds.js";
import type { Education } from "../data/backgrounds.js";
import type { Trauma } from "../data/backgrounds.js";
import type { PersonalityTrait } from "../data/personality.js";
import type { LifeGoal } from "../data/personality.js";
export interface Money {
    gold: number;
    silver: number;
    copper: number;
}
export interface StatusBars {
    hp: number;
    hunger: number;
    thirst: number;
    fatigue: number;
    cleanliness: number;
    social: number;
    mood: number;
    balance: number;
    faith: number;
    fear: number;
}
export interface Reputation {
    public: number;
    court: number;
    guild: number;
    tribe: number;
}
export interface PowerChannels {
    army: number;
    trade: number;
    religion: number;
    knowledge: number;
    court: number;
}
export interface Skills {
    [skillName: string]: number;
}
export interface Moodlet {
    id: string;
    name: string;
    modifier: number;
    duration: number;
    source: string;
}
export interface ActiveQuest {
    id: string;
    name: string;
    type: "main" | "side" | "daily" | "hidden";
    progress: number;
    target: number;
    reward: string;
    expiresAt?: number;
}
export interface Character {
    id: string;
    version: number;
    createdAt: number;
    updatedAt: number;
    playtime: number;
    name: string;
    origin: Origin;
    religion: Religion;
    family: FamilyBackground;
    education: Education;
    trauma: Trauma;
    baseAttributes: Record<AttributeKey, number>;
    attributeModifiers: Record<AttributeKey, number>;
    personality: PersonalityTrait[];
    lifeGoal: LifeGoal;
    money: Money;
    inventory: InventoryItem[];
    status: StatusBars;
    reputation: Reputation;
    power: PowerChannels;
    skills: Skills;
    moodlets: Moodlet[];
    activeQuests: ActiveQuest[];
    level: number;
    xp: number;
    xpToNext: number;
    classId?: string;
    subclassId?: string;
    currentLocation: string;
    currentTime: number;
    dayCount: number;
    killCount: number;
    questsCompleted: number;
    goldEarnedTotal: number;
    goldSpentTotal: number;
    notes: string[];
}
export interface InventoryItem {
    id: string;
    name: string;
    type: "weapon" | "armor" | "shield" | "helmet" | "accessory" | "consumable" | "material" | "tool" | "book" | "quest" | "currency" | "other";
    quantity: number;
    quality: "kaba" | "normal" | "iyi" | "usta" | "efsanevi";
    durability: number;
    maxDurability: number;
    provenance: {
        makerId?: string;
        origin: string;
        year: number;
        masterwork: boolean;
        ownerHistory: string[];
    };
    effects: Record<string, number>;
    equipped: boolean;
    value: Money;
}
export type Difficulty = "kolay" | "normal" | "zor" | "extreme";
export interface GameSettings {
    difficulty: Difficulty;
    permadeath: boolean;
    autosave: boolean;
    autosaveInterval: number;
    showDC: boolean;
    showRolls: boolean;
    compactMode: boolean;
}
export declare const DEFAULT_STATUS: StatusBars;
export declare const DEFAULT_REPUTATION: Reputation;
export declare const DEFAULT_POWER: PowerChannels;
export declare function moneyToCopper(m: Money): number;
export declare function copperToMoney(copper: number): Money;
export declare function formatMoney(m: Money): string;
export declare function addMoney(a: Money, b: Money): Money;
export declare function subtractMoney(a: Money, b: Money): Money;
export declare function canAfford(has: Money, cost: Money): boolean;
export declare function getEffectiveAttributes(char: Character): Record<AttributeKey, number>;
//# sourceMappingURL=character.d.ts.map