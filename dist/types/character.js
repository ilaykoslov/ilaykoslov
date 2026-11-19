export const DEFAULT_STATUS = {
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
export const DEFAULT_REPUTATION = {
    public: 0,
    court: 0,
    guild: 0,
    tribe: 0,
};
export const DEFAULT_POWER = {
    army: 0,
    trade: 0,
    religion: 0,
    knowledge: 0,
    court: 0,
};
export function moneyToCopper(m) {
    return m.gold * 100 + m.silver * 10 + m.copper;
}
export function copperToMoney(copper) {
    const gold = Math.floor(copper / 100);
    copper %= 100;
    const silver = Math.floor(copper / 10);
    copper %= 10;
    return { gold, silver, copper };
}
export function formatMoney(m) {
    const parts = [];
    if (m.gold > 0)
        parts.push(`${m.gold}🥇`);
    if (m.silver > 0)
        parts.push(`${m.silver}🥈`);
    if (m.copper > 0 || parts.length === 0)
        parts.push(`${m.copper}🥉`);
    const total = moneyToCopper(m);
    return `${parts.join(" ")} (${total}🥉)`;
}
export function addMoney(a, b) {
    return copperToMoney(moneyToCopper(a) + moneyToCopper(b));
}
export function subtractMoney(a, b) {
    return copperToMoney(Math.max(0, moneyToCopper(a) - moneyToCopper(b)));
}
export function canAfford(has, cost) {
    return moneyToCopper(has) >= moneyToCopper(cost);
}
export function getEffectiveAttributes(char) {
    const result = {};
    for (const key of ["STR", "INT", "AGI", "CHA", "FAI", "CON"]) {
        result[key] = char.baseAttributes[key] + (char.attributeModifiers[key] || 0);
    }
    return result;
}
//# sourceMappingURL=character.js.map