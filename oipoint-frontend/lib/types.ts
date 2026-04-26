// Mirrors the Pydantic schemas exposed by the backend at /api/v1.

export type Role = "user" | "moderator" | "admin" | "guide";

export interface User {
  id: string;
  email: string;
  name: string;
  role: Role;
  reputation_score: number;
  avatar_url?: string | null;
  created_at: string;
}

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: "bearer";
}

export interface AuthSuccess {
  user: User;
  tokens: TokenPair;
}

export interface Tag {
  id: number | null;
  slug: string;
  label: string;
}

export interface Thread {
  id: string;
  title: string;
  body: string;
  country: string | null;
  city: string | null;
  author_id: string;
  created_at: string;
  tags: Tag[];
  upvotes: number;
  answer_count: number;
  has_accepted_answer: boolean;
}

export interface Answer {
  id: string;
  thread_id: string;
  author_id: string;
  body: string;
  is_accepted: boolean;
  created_at: string;
  upvotes: number;
}

export interface ThreadDetail {
  thread: Thread;
  answers: Answer[];
}

export interface GuideArticle {
  id: string;
  country: string;
  city: string | null;
  category: "visa" | "transport" | "food" | "safety" | "routes";
  title: string;
  content: string;
  last_updated: string;
  author_id: string | null;
}

export interface Business {
  id: string;
  catalog_kind: "place" | "service";
  type: string;
  name: string;
  description: string;
  country: string;
  city: string | null;
  address?: string | null;
  contact_phone?: string | null;
  contact_whatsapp?: string | null;
  website?: string | null;
  price_range?: string | null;
  latitude?: number | null;
  longitude?: number | null;
  verified: boolean;
  verified_at?: string | null;
  created_by: string | null;
  created_at: string;
  rating_avg: number;
  rating_count: number;
}

export interface Review {
  id: string;
  business_id: string;
  user_id: string;
  is_owner_review: boolean;
  rating: number;
  content: string;
  created_at: string;
}

export interface BusinessDetail {
  business: Business;
  reviews: Review[];
}

export interface Badge {
  code: string;
  label: string;
  description: string;
  threshold: number;
}

export interface GuideProfile {
  user_id: string;
  display_name: string;
  country_base: string;
  cities: string;
  languages: string;
  regions: string;
  years_of_experience: number | null;
  experience_items: string;
  certificates: string;
  bio: string;
  contact_links: string;
  contact_whatsapp: string;
  contact_phone: string;
  verification_status: "unverified" | "pending" | "verified";
  verified: boolean;
  created_at: string;
  updated_at: string;
}

export interface GuideListItem {
  user_id: string;
  name: string;
  role: Role;
  reputation_score: number;
  verified: boolean;
  trusted: boolean;
  country_base: string;
  cities: string;
  languages: string;
}

export interface GuideDetail {
  user_id: string;
  name: string;
  role: Role;
  reputation_score: number;
  verified: boolean;
  trusted: boolean;
  profile: GuideProfile;
}

export interface ProfileStats {
  threads: number;
  answers: number;
  reviews: number;
  accepted_answers: number;
}

export interface Profile {
  id: string;
  name: string;
  role: Role;
  reputation_score: number;
  created_at: string;
  badges: Badge[];
  stats: ProfileStats;
}

export interface SearchHit {
  kind: "thread" | "guide" | "business";
  id: string;
  title: string;
  snippet: string;
  score: number;
  country: string | null;
  city: string | null;
  catalog_kind?: "place" | "service" | null;
}

export interface SearchResult {
  provider: string;
  query: string;
  scope: "all" | "threads" | "guide" | "catalog";
  hits: SearchHit[];
}

export interface Report {
  id: string;
  target_type: "thread" | "answer" | "review" | "business";
  target_id: string;
  reporter_id: string;
  reason: string;
  status: "open" | "resolved" | "dismissed";
  created_at: string;
  resolved_at: string | null;
  resolver_id: string | null;
}

export interface ApiError {
  code: string;
  message: string;
}

export interface ApiEnvelope<T> {
  data: T | null;
  error: ApiError | null;
}
