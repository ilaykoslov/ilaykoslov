import * as fs from "fs";
import * as path from "path";
import { fileURLToPath } from "url";
import type { Character, GameSettings } from "../types/character.js";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const SAVE_DIR = path.resolve(__dirname, "../../saves");
const SETTINGS_FILE = path.resolve(__dirname, "../../settings.json");

export function ensureSaveDir(): void {
  if (!fs.existsSync(SAVE_DIR)) {
    fs.mkdirSync(SAVE_DIR, { recursive: true });
  }
}

export function getSavePath(characterId: string): string {
  return path.join(SAVE_DIR, `${characterId}.json`);
}

export function saveCharacter(character: Character): void {
  ensureSaveDir();
  character.updatedAt = Date.now();
  const data = JSON.stringify(character, null, 2);
  fs.writeFileSync(getSavePath(character.id), data, "utf-8");
}

export function loadCharacter(characterId: string): Character | null {
  const filePath = getSavePath(characterId);
  if (!fs.existsSync(filePath)) {
    return null;
  }
  try {
    const data = fs.readFileSync(filePath, "utf-8");
    return JSON.parse(data) as Character;
  } catch (e) {
    console.error("Save load error:", e);
    return null;
  }
}

export function listSaves(): { id: string; name: string; level: number; updatedAt: number; playtime: number }[] {
  ensureSaveDir();
  const files = fs.readdirSync(SAVE_DIR).filter(f => f.endsWith(".json"));
  return files.map(f => {
    const filePath = path.join(SAVE_DIR, f);
    try {
      const data = JSON.parse(fs.readFileSync(filePath, "utf-8"));
      return {
        id: data.id,
        name: data.name,
        level: data.level,
        updatedAt: data.updatedAt,
        playtime: data.playtime,
      };
    } catch {
      return null;
    }
  }).filter((x): x is NonNullable<typeof x> => x !== null);
}

export function deleteSave(characterId: string): boolean {
  const filePath = getSavePath(characterId);
  if (fs.existsSync(filePath)) {
    fs.unlinkSync(filePath);
    return true;
  }
  return false;
}

export function saveSettings(settings: GameSettings): void {
  fs.writeFileSync(SETTINGS_FILE, JSON.stringify(settings, null, 2), "utf-8");
}

export function loadSettings(): GameSettings {
  if (fs.existsSync(SETTINGS_FILE)) {
    try {
      return JSON.parse(fs.readFileSync(SETTINGS_FILE, "utf-8"));
    } catch {
      return getDefaultSettings();
    }
  }
  return getDefaultSettings();
}

export function getDefaultSettings(): GameSettings {
  return {
    difficulty: "normal",
    permadeath: false,
    autosave: true,
    autosaveInterval: 5,
    showDC: true,
    showRolls: true,
    compactMode: false,
  };
}

export function formatPlaytime(seconds: number): string {
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = seconds % 60;
  if (h > 0) return `${h}s ${m}dk ${s}sn`;
  if (m > 0) return `${m}dk ${s}sn`;
  return `${s}sn`;
}