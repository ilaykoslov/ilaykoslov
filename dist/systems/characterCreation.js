import inquirer from "inquirer";
import chalk from "chalk";
import Table from "cli-table3";
import { ORIGINS, getOriginById } from "../data/origins.js";
import { RELIGIONS, getReligionById } from "../data/religions.js";
import { FAMILY_BACKGROUNDS, getFamilyById, EDUCATIONS, getEducationById, TRAUMAS, getTraumaById } from "../data/backgrounds.js";
import { PERSONALITY_AXES, getTraitLabel, LIFE_GOALS, getLifeGoalById } from "../data/personality.js";
import { ATTRIBUTES, ATTRIBUTE_KEYS, BASE_ATTRIBUTES, FREE_POINTS, MAX_AT_START, calculateModifier, validateAttributes } from "../data/attributes.js";
import { DEFAULT_STATUS, DEFAULT_REPUTATION, DEFAULT_POWER, formatMoney, copperToMoney } from "../types/character.js";
import { saveCharacter } from "./save.js";
import { randomUUID } from "crypto";
function clearScreen() {
    console.clear();
}
function printHeader(title) {
    console.log(chalk.cyan.bold("\n╔══════════════════════════════════════════════════════════════╗"));
    console.log(chalk.cyan.bold(`║  ${title.padEnd(56)} ║`));
    console.log(chalk.cyan.bold("╚══════════════════════════════════════════════════════════════╝\n"));
}
function printSection(title) {
    console.log(chalk.yellow.bold(`\n▶ ${title}\n`));
}
function printOriginTable(origins) {
    const table = new Table({
        head: ["#", "Emoji", "Köken", "STR", "INT", "AGI", "CHA", "FAI", "CON", "Yetenek", "Para"],
        colWidths: [4, 6, 22, 5, 5, 5, 5, 5, 5, 18, 12],
        style: { head: ["cyan"], border: ["gray"] },
    });
    for (const o of origins) {
        const money = `${o.startMoney.gold}🥇 ${o.startMoney.silver}🥈 ${o.startMoney.copper}🥉`;
        table.push([
            o.id,
            o.emoji,
            o.name,
            o.bonuses.STR,
            o.bonuses.INT,
            o.bonuses.AGI,
            o.bonuses.CHA,
            o.bonuses.FAI,
            o.bonuses.CON,
            o.skill,
            money,
        ]);
    }
    console.log(table.toString());
}
function printAttributeTable(attrs) {
    const table = new Table({
        head: ["Nitelik", "Emoji", "Değer", "Mod", "Açıklama"],
        colWidths: [14, 8, 8, 8, 40],
        style: { head: ["cyan"], border: ["gray"] },
    });
    for (const key of ATTRIBUTE_KEYS) {
        const val = attrs[key];
        const mod = calculateModifier(val);
        const modStr = mod >= 0 ? `+${mod}` : String(mod);
        table.push([ATTRIBUTES[key].name, ATTRIBUTES[key].emoji, val, modStr, ATTRIBUTES[key].desc]);
    }
    console.log(table.toString());
}
async function step1_origin() {
    printHeader("ADIM 1/6 — KÖKEN SEÇİMİ");
    console.log("Karakterinin kökenini seç. Bu, temel nitelik bonuslarını, başlangıç yeteneğini ve parayı belirler.\n");
    printOriginTable(ORIGINS);
    const { originId } = await inquirer.prompt([{
            type: "input",
            name: "originId",
            message: "Köken numarası gir (1-32) veya isim yaz:",
            validate: (input) => {
                const num = parseInt(input);
                if (!isNaN(num) && num >= 1 && num <= 32)
                    return true;
                const found = ORIGINS.find(o => o.name.toLowerCase().includes(input.toLowerCase()));
                if (found)
                    return true;
                return "Geçersiz seçim. 1-32 arası numara veya isim gir.";
            },
        }]);
    const num = parseInt(originId);
    const origin = !isNaN(num) ? getOriginById(num) : ORIGINS.find(o => o.name.toLowerCase().includes(originId.toLowerCase()));
    if (!origin)
        throw new Error("Köken bulunamadı");
    console.log(chalk.green(`\n✓ Seçildi: ${origin.emoji} ${origin.name}`));
    console.log(chalk.gray(`  ${origin.description}`));
    console.log(chalk.gray(`  Yetenek: ${origin.skill} — ${origin.skillDesc}`));
    console.log(chalk.gray(`  Başlangıç parası: ${formatMoney(origin.startMoney)}`));
    return origin;
}
async function step2_attributes(origin) {
    printHeader("ADIM 2/6 — NİTELİK DAĞITIMI");
    console.log(`Taban her nitelik: ${BASE_ATTRIBUTES}. Serbest dağıtılacak puan: ${FREE_POINTS}.`);
    console.log(`Başlangıçta tek nitelik en fazla ${MAX_AT_START} olabilir. (Sonra ${Object.entries({ STR: 30, INT: 30, AGI: 25, CHA: 30, FAI: 30, CON: 30 }).map(([k, v]) => k + ":" + v).join(", ")})`);
    let attrs = { STR: 10, INT: 10, AGI: 10, CHA: 10, FAI: 10, CON: 10 };
    let remaining = FREE_POINTS;
    // Apply origin bonuses
    for (const key of ATTRIBUTE_KEYS) {
        attrs[key] += origin.bonuses[key];
    }
    while (remaining > 0) {
        clearScreen();
        printHeader(`ADIM 2/6 — NİTELİK DAĞITIMI (Kalan: ${remaining})`);
        printAttributeTable(attrs);
        console.log(chalk.yellow("\nHangi niteliğe +1 eklemek istersin? (Çıkmak için 'q')"));
        const { choice } = await inquirer.prompt([{
                type: "list",
                name: "choice",
                message: "Nitelik seç:",
                choices: [
                    ...ATTRIBUTE_KEYS.map(k => ({
                        name: `${ATTRIBUTES[k].emoji} ${ATTRIBUTES[k].name}: ${attrs[k]} (mod: ${calculateModifier(attrs[k]) >= 0 ? "+" : ""}${calculateModifier(attrs[k])})`,
                        value: k,
                    })),
                    { name: "✓ Tamam (kalan puanları atla)", value: "done" },
                ],
            }]);
        if (choice === "done")
            break;
        const attrKey = choice;
        if (attrs[attrKey] >= MAX_AT_START) {
            console.log(chalk.red(`\n${ATTRIBUTES[attrKey].name} zaten ${MAX_AT_START} (başlangıç üst sınırı).`));
            await new Promise(r => setTimeout(r, 1000));
            continue;
        }
        attrs[attrKey]++;
        remaining--;
    }
    // Validate
    const validation = validateAttributes(attrs);
    if (!validation.valid) {
        console.log(chalk.red("\nHatalar:"));
        validation.errors.forEach(e => console.log(chalk.red(`  - ${e}`)));
        return step2_attributes(origin);
    }
    console.log(chalk.green("\n✓ Nitelikler onaylandı:"));
    printAttributeTable(attrs);
    return attrs;
}
async function step3_background() {
    printHeader("ADIM 3/6 — GEÇMİŞ, EĞİTİM VE TRAVMA");
    // Family
    printSection("Aile Geçmişi");
    const familyTable = new Table({
        head: ["ID", "Aile Türü", "Para Çarpanı", "İtibar", "Özellikler"],
        colWidths: [18, 18, 14, 10, 40],
        style: { head: ["cyan"], border: ["gray"] },
    });
    for (const f of FAMILY_BACKGROUNDS) {
        familyTable.push([f.id, f.name, `×${f.moneyMod}`, f.socialMod >= 0 ? `+${f.socialMod}` : f.socialMod, f.traits.join(", ")]);
    }
    console.log(familyTable.toString());
    const { familyId } = await inquirer.prompt([{
            type: "input",
            name: "familyId",
            message: "Aile ID gir:",
            validate: (input) => FAMILY_BACKGROUNDS.some(f => f.id === input) || "Geçersiz ID",
        }]);
    const family = getFamilyById(familyId);
    console.log(chalk.green(`✓ ${family.name}`));
    // Education
    printSection("Eğitim");
    const eduTable = new Table({
        head: ["ID", "Eğitim", "Beceri Bonusları", "Nitelik"],
        colWidths: [18, 20, 30, 20],
        style: { head: ["cyan"], border: ["gray"] },
    });
    for (const e of EDUCATIONS) {
        const skills = Object.entries(e.skillBonuses).map(([s, v]) => `${s} +${v}`).join(", ") || "—";
        const attr = e.attributeBonus ? `${e.attributeBonus.attr} +${e.attributeBonus.value}` : "—";
        eduTable.push([e.id, e.name, skills, attr]);
    }
    console.log(eduTable.toString());
    const { educationId } = await inquirer.prompt([{
            type: "input",
            name: "educationId",
            message: "Eğitim ID gir:",
            validate: (input) => EDUCATIONS.some(e => e.id === input) || "Geçersiz ID",
        }]);
    const education = getEducationById(educationId);
    console.log(chalk.green(`✓ ${education.name}`));
    // Trauma
    printSection("Travma (İsteğe Bağlı)");
    const traumaTable = new Table({
        head: ["ID", "Travma", "Etkiler"],
        colWidths: [18, 22, 50],
        style: { head: ["cyan"], border: ["gray"] },
    });
    for (const t of TRAUMAS) {
        const eff = [];
        if (t.effects.attributeMod)
            eff.push(...Object.entries(t.effects.attributeMod).map(([k, v]) => `${k} ${v >= 0 ? "+" : ""}${v}`));
        if (t.effects.moodlet)
            eff.push(t.effects.moodlet);
        traumaTable.push([t.id, t.name, eff.join(", ") || "—"]);
    }
    console.log(traumaTable.toString());
    const { traumaId } = await inquirer.prompt([{
            type: "input",
            name: "traumaId",
            message: "Travma ID gir (boş bırakırsan 'none'):",
            default: "none",
            validate: (input) => TRAUMAS.some(t => t.id === input) || "Geçersiz ID",
        }]);
    const trauma = getTraumaById(traumaId);
    console.log(chalk.green(`✓ ${trauma.name}`));
    return { family, education, trauma };
}
async function step4_religion() {
    printHeader("ADIM 4/6 — DİN VE MEZHEP");
    console.log("Karakterinin inancını seç. Bu, toplumsal ilişkileri ve bazı bonusları etkiler.\n");
    const table = new Table({
        head: ["ID", "Emoji", "Din/Mezhep", "Bonus", "Yasaklar"],
        colWidths: [18, 6, 22, 14, 40],
        style: { head: ["cyan"], border: ["gray"] },
    });
    for (const r of RELIGIONS) {
        table.push([
            r.id,
            r.emoji,
            r.name,
            `${r.bonus.attr} +${r.bonus.value}`,
            r.restrictions.join(", "),
        ]);
    }
    console.log(table.toString());
    const { religionId } = await inquirer.prompt([{
            type: "input",
            name: "religionId",
            message: "Din/Mezhep ID gir:",
            validate: (input) => RELIGIONS.some(r => r.id === input) || "Geçersiz ID",
        }]);
    const religion = getReligionById(religionId);
    console.log(chalk.green(`\n✓ ${religion.emoji} ${religion.name}`));
    console.log(chalk.gray(`  ${religion.desc}`));
    console.log(chalk.gray(`  Bonus: ${religion.bonus.attr} +${religion.bonus.value}`));
    console.log(chalk.gray(`  Yasaklar: ${religion.restrictions.join(", ")}`));
    return religion;
}
async function step5_personality_goal() {
    printHeader("ADIM 5/6 — KİŞİLİK VE YAŞAM AMACI");
    // Personality
    printSection("Kişilik Eksenleri (-2 ile +2 arası)");
    const personality = [];
    for (const axis of PERSONALITY_AXES) {
        console.log(chalk.cyan(`\n${axis.name}: ${axis.low} ← → ${axis.high}`));
        console.log(chalk.gray(`  ${axis.desc}`));
        const { value } = await inquirer.prompt([{
                type: "input",
                name: "value",
                message: `  Değer (-2..+2):`,
                default: "0",
                validate: (input) => {
                    const v = parseInt(input);
                    return (!isNaN(v) && v >= -2 && v <= 2) || "−2 ile +2 arası bir tam sayı gir.";
                },
            }]);
        personality.push({ axis: axis.id, value: parseInt(value) });
        console.log(chalk.green(`  ✓ ${getTraitLabel(axis, parseInt(value))}`));
    }
    // Life Goal
    printSection("Yaşam Amacı (Bir kez seçilir, değiştirilemez)");
    const goalTable = new Table({
        head: ["ID", "Emoji", "Amaç", "Kilometre Taşları", "Bitiş Ödülü"],
        colWidths: [12, 6, 12, 35, 35],
        style: { head: ["cyan"], border: ["gray"] },
    });
    for (const g of LIFE_GOALS) {
        const milestones = g.milestones.map(m => m.desc).join(" → ");
        goalTable.push([g.id, g.emoji, g.name, milestones, g.completionReward.name + ": " + g.completionReward.effect]);
    }
    console.log(goalTable.toString());
    const { goalId } = await inquirer.prompt([{
            type: "input",
            name: "goalId",
            message: "Yaşam amacı ID gir:",
            validate: (input) => LIFE_GOALS.some(g => g.id === input) || "Geçersiz ID",
        }]);
    const lifeGoal = getLifeGoalById(goalId);
    console.log(chalk.green(`\n✓ ${lifeGoal.emoji} ${lifeGoal.name}`));
    console.log(chalk.gray(`  ${lifeGoal.desc}`));
    return { personality, lifeGoal };
}
async function step6_name_difficulty() {
    printHeader("ADIM 6/6 — İSİM VE ZORLUK");
    const { name } = await inquirer.prompt([{
            type: "input",
            name: "name",
            message: "Karakter adı:",
            validate: (input) => input.trim().length >= 2 || "En az 2 karakter.",
        }]);
    const difficulties = [
        { name: "Kolay", value: "kolay", desc: "Düşman HP -%25, ödül ×1.2, ölümde kaybın yok" },
        { name: "Normal", value: "normal", desc: "Standart deneyim, ödül ×1.0" },
        { name: "Zor", value: "zor", desc: "Düşman HP +%25, hasar +%20, ödül ×1.5, ölümde envanter kaybı" },
        { name: "Extreme", value: "extreme", desc: "Düşman HP +%50, hasar +%50, permadeath, ödül ×2.0" },
    ];
    console.log("\nZorluk seviyesi:");
    const diffTable = new Table({
        head: ["Seçenek", "Zorluk", "Açıklama"],
        colWidths: [10, 12, 68],
        style: { head: ["cyan"], border: ["gray"] },
    });
    for (const d of difficulties) {
        diffTable.push([d.value, d.name, d.desc]);
    }
    console.log(diffTable.toString());
    const { difficulty } = await inquirer.prompt([{
            type: "list",
            name: "difficulty",
            message: "Zorluk seç:",
            choices: difficulties.map(d => ({ name: `${d.name} (${d.value})`, value: d.value })),
            default: "normal",
        }]);
    return { name: name.trim(), difficulty: difficulty };
}
function calculateStartMoney(origin, family) {
    const base = origin.startMoney;
    const totalCopper = Math.round((base.gold * 100 + base.silver * 10 + base.copper) * family.moneyMod);
    return copperToMoney(totalCopper);
}
function applyBackgroundMods(attrs, family, education, trauma, religion) {
    const result = { ...attrs };
    // Education attribute bonus
    if (education.attributeBonus) {
        result[education.attributeBonus.attr] += education.attributeBonus.value;
    }
    // Trauma attribute mods
    if (trauma.effects.attributeMod) {
        for (const [key, val] of Object.entries(trauma.effects.attributeMod)) {
            result[key] = (result[key] || 10) + val;
        }
    }
    // Religion bonus
    result[religion.bonus.attr] += religion.bonus.value;
    // Clamp to caps
    const caps = { STR: 30, INT: 30, AGI: 25, CHA: 30, FAI: 30, CON: 30 };
    for (const key of ATTRIBUTE_KEYS) {
        if (result[key] > caps[key]) {
            result[key] = caps[key];
        }
    }
    return result;
}
export async function runCharacterCreation() {
    clearScreen();
    console.log(chalk.cyan.bold(`
╔════════════════════════════════════════════════════════════════════╗
║                                                               ║
║     🏰 SELÇUKLU 1141: HORASAN'DAN ANADOLU'YA 🏰                ║
║                                                               ║
║     Tarihî Metin Tabanlı RPG — Karakter Oluşturma            ║
║                                                               ║
╚════════════════════════════════════════════════════════════════════╝
  `));
    // Step 1: Origin
    const origin = await step1_origin();
    await new Promise(r => setTimeout(r, 500));
    // Step 2: Attributes
    const baseAttrs = await step2_attributes(origin);
    await new Promise(r => setTimeout(r, 500));
    // Step 3: Background
    const { family, education, trauma } = await step3_background();
    await new Promise(r => setTimeout(r, 500));
    // Step 4: Religion
    const religion = await step4_religion();
    await new Promise(r => setTimeout(r, 500));
    // Step 5: Personality & Goal
    const { personality, lifeGoal } = await step5_personality_goal();
    await new Promise(r => setTimeout(r, 500));
    // Step 6: Name & Difficulty
    const { name, difficulty } = await step6_name_difficulty();
    // Finalize attributes
    const finalAttrs = applyBackgroundMods(baseAttrs, family, education, trauma, religion);
    // Calculate money
    const money = calculateStartMoney(origin, family);
    // Create character
    const now = Date.now();
    const character = {
        id: randomUUID(),
        version: 1,
        createdAt: now,
        updatedAt: now,
        playtime: 0,
        name,
        origin,
        religion,
        family,
        education,
        trauma,
        baseAttributes: finalAttrs,
        attributeModifiers: { STR: 0, INT: 0, AGI: 0, CHA: 0, FAI: 0, CON: 0 },
        personality,
        lifeGoal,
        money,
        inventory: [],
        status: { ...DEFAULT_STATUS },
        reputation: { ...DEFAULT_REPUTATION },
        power: { ...DEFAULT_POWER },
        skills: {},
        moodlets: [],
        activeQuests: [],
        level: 1,
        xp: 0,
        xpToNext: 100,
        currentLocation: "karatay_village",
        currentTime: 0, // 20 Safer 536 H = September 1141
        dayCount: 1,
        killCount: 0,
        questsCompleted: 0,
        goldEarnedTotal: moneyToCopper(money),
        goldSpentTotal: 0,
        notes: [],
    };
    // Add origin skill
    character.skills[origin.skill] = 1;
    // Add education skill bonuses
    for (const [skill, bonus] of Object.entries(education.skillBonuses)) {
        character.skills[skill] = (character.skills[skill] || 0) + bonus;
    }
    // Add trauma moodlet if any
    if (trauma.effects.moodlet) {
        character.moodlets.push({
            id: `trauma_${trauma.id}`,
            name: trauma.name,
            modifier: trauma.effects.moodlet.includes("-") ? -2 : 1,
            duration: trauma.effects.moodlet.includes("gün") ? parseInt(trauma.effects.moodlet) * 24 : 168,
            source: "travma",
        });
    }
    // Save
    saveCharacter(character);
    // Summary
    clearScreen();
    printHeader("KARAKTER OLUŞTURULDU!");
    const summaryTable = new Table({
        head: ["Özellik", "Değer"],
        colWidths: [20, 70],
        style: { head: ["cyan"], border: ["gray"] },
    });
    summaryTable.push(["İsim", name], ["Köken", `${origin.emoji} ${origin.name}`], ["Din", `${religion.emoji} ${religion.name}`], ["Aile", family.name], ["Eğitim", education.name], ["Travma", trauma.name], ["Yaşam Amacı", `${lifeGoal.emoji} ${lifeGoal.name}`], ["Zorluk", difficulty], ["Para", formatMoney(money)], ["", ""], ["STR", `${finalAttrs.STR} (mod ${calculateModifier(finalAttrs.STR) >= 0 ? "+" : ""}${calculateModifier(finalAttrs.STR)})`], ["INT", `${finalAttrs.INT} (mod ${calculateModifier(finalAttrs.INT) >= 0 ? "+" : ""}${calculateModifier(finalAttrs.INT)})`], ["AGI", `${finalAttrs.AGI} (mod ${calculateModifier(finalAttrs.AGI) >= 0 ? "+" : ""}${calculateModifier(finalAttrs.AGI)})`], ["CHA", `${finalAttrs.CHA} (mod ${calculateModifier(finalAttrs.CHA) >= 0 ? "+" : ""}${calculateModifier(finalAttrs.CHA)})`], ["FAI", `${finalAttrs.FAI} (mod ${calculateModifier(finalAttrs.FAI) >= 0 ? "+" : ""}${calculateModifier(finalAttrs.FAI)})`], ["CON", `${finalAttrs.CON} (mod ${calculateModifier(finalAttrs.CON) >= 0 ? "+" : ""}${calculateModifier(finalAttrs.CON)})`]);
    console.log(summaryTable.toString());
    console.log(chalk.cyan.bold("\nKayıt ID: ") + chalk.white(character.id));
    console.log(chalk.gray("\nOyun başlatılıyor...\n"));
    return character;
}
function moneyToCopper(m) {
    return m.gold * 100 + m.silver * 10 + m.copper;
}
//# sourceMappingURL=characterCreation.js.map