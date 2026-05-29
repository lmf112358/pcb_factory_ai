// 核心类型定义（与 shared/schemas/cooling.py 对齐）

export enum ProductCategory {
  NORMAL_PCB = 'NORMAL_PCB',
  HDI = 'HDI',
  HF_HS = 'HF_HS',
  IC_SUBSTRATE = 'IC_SUBSTRATE',
  THICK_CU = 'THICK_CU',
  METAL_CERAMIC = 'METAL_CERAMIC',
  EMBEDDED = 'EMBEDDED',
  RIGID_FLEX = 'RIGID_FLEX',
}

export interface Factory {
  factory_id: string;
  name: string;
  location?: string;
  total_area?: number;
}

export interface Process {
  process_id: string;
  process_name: string;
  product_category: ProductCategory;
  area: number;
  height: number;
  base_cooling_load_per_sqm: number;
  num_personnel: number;
  total_equipment_heat_power: number;
  total_lighting_power: number;
}

export interface DynamicFactors {
  G: number;
  C: number;
  S: number;
  W: number;
  O: number;
  L: number;
  A: number;
  E: number;
  COP: number;
}

export interface StaticResult {
  base_load: number;
  personnel_load: number;
  equipment_load: number;
  lighting_load: number;
  static_cooling_load_normal: number;
}

export interface DynamicResult {
  k_factor: number;
  hourly_cooling_demand: number;
  dynamic_cooling_lower_bound?: number;
  dynamic_cooling_upper_bound?: number;
  is_clamped: boolean;
}
