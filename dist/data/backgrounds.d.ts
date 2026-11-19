export interface FamilyBackground {
    id: string;
    name: string;
    desc: string;
    moneyMod: number;
    socialMod: number;
    traits: string[];
}
export declare const FAMILY_BACKGROUNDS: FamilyBackground[];
export interface Education {
    id: string;
    name: string;
    desc: string;
    skillBonuses: Record<string, number>;
    attributeBonus: {
        attr: string;
        value: number;
    } | null;
}
export declare const EDUCATIONS: Education[];
export interface Trauma {
    id: string;
    name: string;
    desc: string;
    effects: {
        attributeMod?: Record<string, number>;
        skillMod?: Record<string, number>;
        statusMod?: Record<string, number>;
        moodlet?: string;
    };
}
export declare const TRAUMAS: Trauma[];
export declare function getFamilyById(id: string): FamilyBackground | undefined;
export declare function getEducationById(id: string): Education | undefined;
export declare function getTraumaById(id: string): Trauma | undefined;
//# sourceMappingURL=backgrounds.d.ts.map