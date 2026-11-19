export type AttributeKey = "STR" | "INT" | "AGI" | "CHA" | "FAI" | "CON";
export declare const ATTRIBUTES: Record<AttributeKey, {
    name: string;
    emoji: string;
    desc: string;
}>;
export declare const ATTRIBUTE_KEYS: AttributeKey[];
export declare function calculateModifier(value: number): number;
export declare const BASE_ATTRIBUTES = 10;
export declare const FREE_POINTS = 10;
export declare const MAX_AT_START = 18;
export declare const ATTRIBUTE_CAPS: Record<AttributeKey, number>;
export declare function getAttributeTotal(attrs: Record<AttributeKey, number>): number;
export declare function validateAttributes(attrs: Record<AttributeKey, number>): {
    valid: boolean;
    errors: string[];
};
//# sourceMappingURL=attributes.d.ts.map