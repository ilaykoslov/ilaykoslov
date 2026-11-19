import { runCharacterCreation } from "./systems/characterCreation.js";
import { loadSettings } from "./systems/save.js";
async function main() {
    try {
        // Load settings
        const settings = loadSettings();
        // Run character creation
        const character = await runCharacterCreation();
        console.log("Karakter başarıyla oluşturuldu ve kaydedildi!");
        console.log(`Kaydedildi: saves/${character.id}.json`);
        process.exit(0);
    }
    catch (error) {
        console.error("Hata:", error);
        process.exit(1);
    }
}
main();
//# sourceMappingURL=index.js.map