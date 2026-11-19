export interface Religion {
  id: string;
  name: string;
  emoji: string;
  desc: string;
  bonus: { attr: "FAI" | "INT" | "CHA" | "CON"; value: number };
  restrictions: string[];
}

export const RELIGIONS: Religion[] = [
  {
    id: "sunni_hanafi",
    name: "Sünni (Hânefi)",
    emoji: "☪️",
    desc: "Resmi mezhep, akıl ve reyhin ön planda, kanunî esneklik.",
    bonus: { attr: "FAI", value: 1 },
    restrictions: ["Şarap yasağı", "Kumar yasağı", "Faiz (riba) yasağı"],
  },
  {
    id: "sunni_shafii",
    name: "Sünni (Şafii)",
    emoji: "☪️",
    desc: "Hadise dayalı, sahabe ruhu, Şam ve Mısır'da yaygın.",
    bonus: { attr: "FAI", value: 1 },
    restrictions: ["Şarap yasağı", "Kumar yasağı"],
  },
  {
    id: "sunni_hanbali",
    name: "Sünni (Hanbeli)",
    emoji: "☪️",
    desc: "Nass (Kur'an-Sünnet) bağlayıcı, katı taklid, Bagdad merkezli.",
    bonus: { attr: "FAI", value: 2 },
    restrictions: ["Şarap yasağı", "Kumar yasağı", "Müzik/sema yasağı", "Felsefe yasağı"],
  },
  {
    id: "sunni_maliki",
    name: "Sünni (Maliki)",
    emoji: "☪️",
    desc: "Medeni uygulama (amel-i ehl-i Medine) esas, Andalucía ve Kuzey Afrika.",
    bonus: { attr: "INT", value: 1 },
    restrictions: ["Şarap yasağı", "Kumar yasağı"],
  },
  {
    id: "shiite_caferi",
    name: "Şii (Câferi)",
    emoji: "☪️",
    desc: "İmamlık, aklî delil, gizli ilim (batın), gey ve muta nikahı.",
    bonus: { attr: "INT", value: 1 },
    restrictions: ["Şarap yasağı", "Kumar yasağı", "Taqiya (gizli inanç)"],
  },
  {
    id: "shiite_ismaili",
    name: "Şii (İsmaili/Batını)",
    emoji: "🔮",
    desc: "Gizli ilim (batın), da'i tebliği, Alamut hassa fedaileri.",
    bonus: { attr: "INT", value: 2 },
    restrictions: ["Şarap yasağı", "Kumar yasağı", "Gizli ritüeller", "Dış dünyaya kapalı"],
  },
  {
    id: "alewi_bektasi",
    name: "Alevi-Bektaşi",
    emoji: "🪔",
    desc: "İnsan-ı Kamil, cem ayini, sema, ahilik/fütüvvet ile iç içe.",
    bonus: { attr: "CHA", value: 1 },
    restrictions: ["Şarap (mayasız) içilebilir", "Cem'de kadın-erkek birlikte", "Formel ibadet yerine kalp"],
  },
  {
    id: "christian_orthodox",
    name: "Hıristiyan (Ortodoks)",
    emoji: "✝️",
    desc: "Bizans imparatorluğu resmi dini, ikona tapınma, papazlık evliliği serbest.",
    bonus: { attr: "INT", value: 1 },
    restrictions: ["Oruç (büyük oruç)", "İkona saygı", "Patrikhane otoritesi"],
  },
  {
    id: "christian_armenian",
    name: "Hıristiyan (Ermeni/Gregoryen)",
    emoji: "✝️",
    desc: "Miaphisit, kendi katolikoğu, özgün litürji ve takvim.",
    bonus: { attr: "INT", value: 1 },
    restrictions: ["Oruç kuralları", "Kendi kilise hiyerarşisi"],
  },
  {
    id: "jewish",
    name: "Yahudi",
    emoji: "✡️",
    desc: "Torah ve Talmud, haham (rahip), sabat (şabat), koşer yemek kuralları.",
    bonus: { attr: "INT", value: 2 },
    restrictions: ["Sabat yasağı (iş yapma)", "Koşer yemek", "Hırıra yasağı"],
  },
  {
    id: "yazidi",
    name: "Yezidi",
    emoji: "🦚",
    desc: "Melek Tâvus, dualist köken, şer batıl, Lalış ziyareti, gizli ritüeller.",
    bonus: { attr: "FAI", value: 2 },
    restrictions: ["Gizli inanç", "Dışarıya kapalı", "Yazid ibn Muaviye tabusu"],
  },
  {
    id: "zoroastrian",
    name: "Zoroastri (Keşişlik)",
    emoji: "🔥",
    desc: "Ahura Mazda, ateş tapınağı, iyi/kötü savaş, nağdın (müdafaa) kavramı.",
    bonus: { attr: "FAI", value: 1 },
    restrictions: ["Ateş kutsal", "Ölü toprağa verilmez", "Temizlik ritüelleri"],
  },
  {
    id: "tengriist",
    name: "Tengrici (Gök Tanrı)",
    emoji: "🐺",
    desc: "Gök Tanrı (Köke Tengri), Yer Ana (Etügen), şaman, bozkır gelenekleri.",
    bonus: { attr: "CON", value: 1 },
    restrictions: ["Doğa kutsal", "At kurbanı", "Evlilik/ölüm törenleri"],
  },
];

export function getReligionById(id: string): Religion | undefined {
  return RELIGIONS.find(r => r.id === id);
}