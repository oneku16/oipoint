export const COUNTRIES = [
  { code: "kz", label: "Kazakhstan" },
  { code: "kg", label: "Kyrgyzstan" },
  { code: "uz", label: "Uzbekistan" },
  { code: "tj", label: "Tajikistan" },
  { code: "tm", label: "Turkmenistan" },
] as const;

export const GUIDE_CATEGORIES = [
  { value: "visa", label: "Visa" },
  { value: "transport", label: "Transport" },
  { value: "food", label: "Food" },
  { value: "safety", label: "Safety" },
  { value: "routes", label: "Routes" },
] as const;

export const BUSINESS_TYPES = [
  { value: "guide", label: "Guides" },
  { value: "hotel", label: "Hotels" },
  { value: "cafe", label: "Cafés" },
  { value: "rental", label: "Rentals" },
] as const;

export const PLACE_TYPES = [
  { value: "restaurant", label: "Restaurants" },
  { value: "cafe", label: "Cafés" },
  { value: "natural_location", label: "Nature" },
  { value: "landmark", label: "Landmarks" },
  { value: "attraction", label: "Attractions" },
  { value: "museum", label: "Museums" },
  { value: "historical_site", label: "Historical sites" },
  { value: "other", label: "Other" },
] as const;

export const SERVICE_TYPES = [
  { value: "tour", label: "Tours" },
  { value: "tour_guide", label: "Tour guides" },
  { value: "tour_firm", label: "Tour firms" },
  { value: "yurt_stay", label: "Yurt stays" },
  { value: "car_rental", label: "Car rental" },
  { value: "horse_rental", label: "Horse rental" },
  { value: "transport", label: "Transport" },
  { value: "accommodation", label: "Accommodation" },
  { value: "experience", label: "Experiences" },
  { value: "other", label: "Other" },
] as const;

export function countryLabel(code?: string | null): string {
  if (!code) return "";
  return COUNTRIES.find((c) => c.code === code)?.label ?? code.toUpperCase();
}
