export interface County {
    fips: string;
    name: string;
    state: string;
    foodInsecurityRate: number;
    lowAccessPct: number;
    snapPct: number;
    childPovertyRate: number;
    medianIncome: number;
  }
  
  export type ResourceType = "food_bank" | "pantry" | "meal_program";
  
  export interface Resource {
    id: string;
    name: string;
    type: ResourceType;
    address: string;
    lat: number;
    lng: number;
    phone?: string;
    websiteUrl?: string;
    hours?: string;
  }