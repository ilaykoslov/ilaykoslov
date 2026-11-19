export interface PersonalityAxis {
    id: string;
    name: string;
    low: string;
    high: string;
    desc: string;
}
export declare const PERSONALITY_AXES: PersonalityAxis[];
export type PersonalityTrait = {
    axis: string;
    value: number;
};
export declare function getTraitLabel(axis: PersonalityAxis, value: number): string;
export interface LifeGoal {
    id: string;
    name: string;
    emoji: string;
    desc: string;
    milestones: {
        desc: string;
        reward: string;
    }[];
    completionReward: {
        name: string;
        effect: string;
    };
}
export declare const LIFE_GOALS: LifeGoal[];
export declare function getLifeGoalById(id: string): LifeGoal | undefined;
//# sourceMappingURL=personality.d.ts.map