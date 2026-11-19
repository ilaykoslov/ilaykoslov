export interface Religion {
    id: string;
    name: string;
    emoji: string;
    desc: string;
    bonus: {
        attr: "FAI" | "INT" | "CHA" | "CON";
        value: number;
    };
    restrictions: string[];
}
export declare const RELIGIONS: Religion[];
export declare function getReligionById(id: string): Religion | undefined;
//# sourceMappingURL=religions.d.ts.map