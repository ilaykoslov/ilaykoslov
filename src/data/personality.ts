export interface PersonalityAxis {
  id: string;
  name: string;
  low: string;
  high: string;
  desc: string;
}

export const PERSONALITY_AXES: PersonalityAxis[] = [
  {
    id: "courage",
    name: "Cesaret",
    low: "Korkak",
    high: "Cesur",
    desc: "Tehlikeye karşı duruş: kaçma mı, yüzleşme mi?",
  },
  {
    id: "generosity",
    name: "Cömertlik",
    low: "Cimri",
    high: "Cömert",
    desc: "Mal paylaşımı: biriktirme mi, dağıtma mı?",
  },
  {
    id: "piety",
    name: "Dindarlık",
    low: "Laik/Dünyevi",
    high: "Dindar",
    desc: "İnanç ve ritüel bağlılığı: serbest mi, katı mı?",
  },
  {
    id: "honesty",
    name: "Dürüstlük",
    low: "Kurnaz",
    high: "Dürüst",
    desc: "Söz ve eylem tutarlılığı: hile mi, şeffaflık mı?",
  },
];

export type PersonalityTrait = {
  axis: string;
  value: number; // -2 to +2
};

export function getTraitLabel(axis: PersonalityAxis, value: number): string {
  if (value <= -2) return axis.low;
  if (value >= 2) return axis.high;
  if (value === -1) return `Biraz ${axis.low.toLowerCase()}`;
  if (value === 1) return `Biraz ${axis.high.toLowerCase()}`;
  return "Dengeli";
}

export interface LifeGoal {
  id: string;
  name: string;
  emoji: string;
  desc: string;
  milestones: { desc: string; reward: string }[];
  completionReward: { name: string; effect: string };
}

export const LIFE_GOALS: LifeGoal[] = [
  {
    id: "wealth",
    name: "Servet",
    emoji: "💰",
    desc: "Zengin ol, ticaret-imparatorluğu kur, altın yığ.",
    milestones: [
      { desc: "100🥇 biriktir", reward: "Küçük dükkân" },
      { desc: "Kervan kur", reward: "Yolcu/esya taşıma" },
      { desc: "1000🥇 ulaş", reward: "Ticaret şehri etkisi" },
    ],
    completionReward: { name: "Bereket Eli", effect: "Tüm ticaret kazancı +%5" },
  },
  {
    id: "knowledge",
    name: "İlim",
    emoji: "📚",
    desc: "Bilgi topla, kitap yaz, müderris ol, bilim insanı yetiştir.",
    milestones: [
      { desc: "5 kitap oku/yaz", reward: "Kütüphane erişimi" },
      { desc: "10 ders ver", reward: "Talebe edinme" },
      { desc: "Müderrisliği al", reward: "Medrese maaşı" },
    ],
    completionReward: { name: "Bilge Bakış", effect: "INT +1, ilim kazancı +%10" },
  },
  {
    id: "family",
    name: "Aile",
    emoji: "🏠",
    desc: "Evlen, çocuk yetiştir, hane kur, soyunu sürdür.",
    milestones: [
      { desc: "Evlen", reward: "Eş ve ortak ev" },
      { desc: "2 çocuk yetiştir", reward: "Torun şansı" },
      { desc: "Konak sahibi ol", reward: "Hane personeli" },
    ],
    completionReward: { name: "Ocak Başı", effect: "Hane bonusu +10, aile desteği" },
  },
  {
    id: "power",
    name: "Güç",
    emoji: "⚔️",
    desc: "Sword seviyesi 25, kale sahibi ol, 100 asker komuta et.",
    milestones: [
      { desc: "Savaşçı 25. seviye", reward: "Kale tapusu" },
      { desc: "Kale inşa/al", reward: "Vergi geliri" },
      { desc: "100 asker topla", reward: "Tümen komutanlığı" },
    ],
    completionReward: { name: "Kartal Bakış", effect: "Savaş zarları +1, itibar +%10" },
  },
  {
    id: "faith",
    name: "İman",
    emoji: "🙏",
    desc: "Tarika girişi, ziyaret, İman 90+, ruhani rehber ol.",
    milestones: [
      { desc: "Tarika gir", reward: "Şeyh/Mürşit" },
      { desc: "3 ziyaret tamamla", reward: "Ruhani güç" },
      { desc: "İman 90+", reward: "Halife/Şeyhülislam görüşmesi" },
    ],
    completionReward: { name: "Nürani Sakinlik", effect: "Korku −%50, ruhsal direnç +2" },
  },
  {
    id: "fame",
    name: "Şöhret",
    emoji: "🌟",
    desc: "Destan yazdır, turnuva kazan, halkın dilinde ol.",
    milestones: [
      { desc: "İlk 10 levha", reward: "Halk ozanı statüsü" },
      { desc: "Turnuva kazan", reward: "Şehre tanınma" },
      { desc: "Destan yazılsın", reward: "Tarihe geçme" },
    ],
    completionReward: { name: "Halkın Sevgisi", effect: "Halk itibarı +%25, fiyat indirimi" },
  },
];

export function getLifeGoalById(id: string): LifeGoal | undefined {
  return LIFE_GOALS.find(g => g.id === id);
}