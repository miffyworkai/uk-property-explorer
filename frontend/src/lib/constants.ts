export const UK_CENTER = {
  lat: 52.5,
  lng: -1.5,
  zoom: 6,
} as const;

export const PROPERTY_TYPE_LABELS: Record<string, string> = {
  D: "Detached",
  S: "Semi-Detached",
  T: "Terraced",
  F: "Flat/Maisonette",
  O: "Other",
};

export const EPC_RATING_COLORS: Record<string, string> = {
  A: "#008054",
  B: "#19b459",
  C: "#8dce46",
  D: "#ffd500",
  E: "#fcaa65",
  F: "#ef8023",
  G: "#e9153b",
};

export const TENURE_LABELS: Record<string, string> = {
  F: "Freehold",
  L: "Leasehold",
  U: "Unknown",
};

export const OLD_NEW_LABELS: Record<string, string> = {
  Y: "New Build",
  N: "Established",
};
