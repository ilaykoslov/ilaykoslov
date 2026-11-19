import type { Character, GameSettings } from "../types/character.js";
export declare function ensureSaveDir(): void;
export declare function getSavePath(characterId: string): string;
export declare function saveCharacter(character: Character): void;
export declare function loadCharacter(characterId: string): Character | null;
export declare function listSaves(): {
    id: string;
    name: string;
    level: number;
    updatedAt: number;
    playtime: number;
}[];
export declare function deleteSave(characterId: string): boolean;
export declare function saveSettings(settings: GameSettings): void;
export declare function loadSettings(): GameSettings;
export declare function getDefaultSettings(): GameSettings;
export declare function formatPlaytime(seconds: number): string;
//# sourceMappingURL=save.d.ts.map