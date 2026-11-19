export interface FamilyBackground {
  id: string;
  name: string;
  desc: string;
  moneyMod: number; // multiplier for start money
  socialMod: number; // reputation bonus
  traits: string[];
}

export const FAMILY_BACKGROUNDS: FamilyBackground[] = [
  {
    id: "noble",
    name: "Soğlu Aile",
    desc: "Bey, atabek veya vali soyundan. Mülk, asker ve itibar mirası.",
    moneyMod: 3.0,
    socialMod: 15,
    traits: ["Eğitimli", "İtibar başlangıcı +15", "Düşman olabilir"],
  },
  {
    id: "merchant",
    name: "Tüccar Ailesi",
    desc: "Kervanbaşı veya sarraf babası. Para akar, söz geçer.",
    moneyMod: 2.5,
    socialMod: 5,
    traits: ["Pazarlık +1", "Şehir itibarı +10", "Borç takibi"],
  },
  {
    id: "artisan",
    name: "Zanaatkar Ailesi",
    desc: "Lonca ustası babası. El becerisi ve fütüvvet namesi mirası.",
    moneyMod: 1.5,
    socialMod: 5,
    traits: ["Zanaat +1", "Lonca kabulü kolay", "Üretim hızı +%10"],
  },
  {
    id: "farmer",
    name: "Çiftçi Ailesi",
    desc: "Toprağı işleyen, vergi veren, sultanın reayasından.",
    moneyMod: 0.8,
    socialMod: 0,
    traits: ["Tarım +1", "Açlık direnci +2", "Halk itibarı +5"],
  },
  {
    id: "nomad",
    name: "Göçebe Ailesi",
    desc: "Yaylak-kışlak göçü, sürü sahibi, özgürlük sever.",
    moneyMod: 1.0,
    socialMod: -5,
    traits: ["Hayvancılık +1", "Seyahat hızı +%20", "Şehir yabancısı"],
  },
  {
    id: "slave",
    name: "Köle/Kul Kökenli",
    desc: "Esir düştü, kul oldı, sonra azat edildi veya kaçtı.",
    moneyMod: 0.3,
    socialMod: -15,
    traits: ["Dayanıklılık +2", "İtaat/Direniş", "Geçmiş izleri"],
  },
  {
    id: "orphan",
    name: "Yetim/İbnes sebil",
    desc: "Savaş, veba veya faciada ailesini kaybetti. Hayat okulunda yetişti.",
    moneyMod: 0.5,
    socialMod: -10,
    traits: ["Hayatta kalma +2", "Gizli beceriler", "Güven sorunu"],
  },
  {
    id: "scholar",
    name: "İlim Ailesi",
    desc: "Müderris, kadi veya hoca babası. Kitap ve kalem ev kültürü.",
    moneyMod: 1.2,
    socialMod: 10,
    traits: ["İlim +1", "Medrese kabulü kolay", "Fiziksel zayıf"],
  },
];

export interface Education {
  id: string;
  name: string;
  desc: string;
  skillBonuses: Record<string, number>;
  attributeBonus: { attr: string; value: number } | null;
}

export const EDUCATIONS: Education[] = [
  {
    id: "medrese",
    name: "Medrese Eğitimi",
    desc: "Nizamiye medreselerinde ilim, fıkh, kelam, mantık öğrenildi.",
    skillBonuses: { "Belâgat": 1, "Tababet": 1, "Müderrislik": 1 },
    attributeBonus: { attr: "INT", value: 1 },
  },
  {
    id: "military",
    name: "Askeri Eğitim (Kale/Tımarlı)",
    desc: "Kale muhafızlığı, sipahi tümenleri, kılıç-kalkan, at yetiştirme.",
    skillBonuses: { "Kılıç-Kalkan": 1, "Atlı Okçuluk": 1, "Turan Taktiği": 1 },
    attributeBonus: { attr: "STR", value: 1 },
  },
  {
    id: "apprentice",
    name: "Çıraklık (Ahilik/Lonca)",
    desc: "Usta-yiğit çarşısında, fütüvvetnamesi altında zanaat öğrenildi.",
    skillBonuses: { "Zanaatkârlık": 1, "Pazarlık": 1 },
    attributeBonus: { attr: "CHA", value: 1 },
  },
  {
    id: "farmer_life",
    name: "Tarım Hayatı",
    desc: "Tarlada, bağında, değilimede büyüdü. Mevsimlerin ritmi kanında.",
    skillBonuses: { "Tarım Bilgisi": 1, "Hayvancılık": 1 },
    attributeBonus: { attr: "CON", value: 1 },
  },
  {
    id: "street",
    name: "Sokak Okulu",
    desc: "Çarşı, han, pazar yerleri. Hayat öğretti, kimse öğretmedi.",
    skillBonuses: { "Casus Gözü": 1, "Kılık Değiştirme": 1, "Pazarlık": 1 },
    attributeBonus: { attr: "AGI", value: 1 },
  },
  {
    id: "none",
    name: "Resmi Eğitim Yok",
    desc: "Ana-babadan, torundan, yaşamdan öğrendi. Saf doğal yetenek.",
    skillBonuses: {},
    attributeBonus: null,
  },
];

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

export const TRAUMAS: Trauma[] = [
  {
    id: "war_loss",
    name: "Savaşta Aile Kaybı",
    desc: "Savaşta anne, baba veya kardeşini kaybetti. İntikam veya barış arayışı.",
    effects: { attributeMod: { FAI: 1, CHA: -1 }, moodlet: "Yas (-3, 7 gün)" },
  },
  {
    id: "plague_survivor",
    name: "Veba Sağlığı",
    desc: "Kara Veba'yı yaşadı, sağ kaldı ama izler bıraktı.",
    effects: { attributeMod: { CON: 2, STR: -1 }, statusMod: { hastalık_direnci: 20 } },
  },
  {
    id: "betrayal",
    name: "İhanet/Alđatılma",
    desc: "En güvenilen dost veya sevgilisi ihanet etti. Güven zayıfladı.",
    effects: { attributeMod: { CHA: -1, INT: 1 }, moodlet: "Utanç (-2, 2 gün)" },
  },
  {
    id: "slavery",
    name: "Esirlik/Kölelik",
    desc: "Bir süre esir veya köle olarak yaşadı. Beden ve ruh yaralandı.",
    effects: { attributeMod: { CON: 1, FAI: -1 }, moodlet: "Korku (+10)" },
  },
  {
    id: "injury",
    name: "Kalıcı Yaralanma",
    desc: "Savaşta veya kazada kalıcı bir yaralandı. Yengeç yürür veya kolu tutmaz.",
    effects: { attributeMod: { STR: -1, AGI: -1, CON: 1 }, moodlet: "Yara (-1)" },
  },
  {
    id: "exile",
    name: "Sürgün/Yürek Yarası",
    desc: "Toprağından, sevdiklerinden uzaklaştırıldı. Özlem ve hüzün.",
    effects: { attributeMod: { FAI: 1, CHA: -1 }, moodlet: "Kederli (-2)" },
  },
  {
    id: "none",
    name: "Belirgin Travma Yok",
    desc: "Çocluk ve gençlik nispeten normal geçti. Büyük bir şok yaşanmadı.",
    effects: {},
  },
];

export function getFamilyById(id: string): FamilyBackground | undefined {
  return FAMILY_BACKGROUNDS.find(f => f.id === id);
}

export function getEducationById(id: string): Education | undefined {
  return EDUCATIONS.find(e => e.id === id);
}

export function getTraumaById(id: string): Trauma | undefined {
  return TRAUMAS.find(t => t.id === id);
}