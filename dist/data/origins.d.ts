export interface Origin {
    id: number;
    name: string;
    emoji: string;
    bonuses: {
        STR: number;
        INT: number;
        AGI: number;
        CHA: number;
        FAI: number;
        CON: number;
    };
    skill: string;
    skillDesc: string;
    startMoney: {
        gold: number;
        silver: number;
        copper: number;
    };
    description: string;
}
export declare const ORIGINS: Origin[];
export declare function getOriginById(id: number): Origin | undefined;
export declare function getOriginByName(name: string): Origin | undefined;
//# sourceMappingURL=origins.d.ts.map