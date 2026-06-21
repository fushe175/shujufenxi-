export interface ProvinceData {
  region: string;
  province: string;
  amount: number;
  amountMoM: number;
  customers: number;
  customersMoM: number;
  avgOrderValue: number;
  avgOrderValueMoM: number;
}

export interface ProductData {
  period: string;
  amount: number;
  percentage: number;
  amountMoM: number;
  customers: number;
  customersMoM: number;
  avgOrderValue: number;
  avgOrderValueMoM: number;
}

export interface MonthlySummary {
  amount: number;
  customers: number;
  avgOrderValue: number;
  amountMoM: number;
  customersMoM: number;
  avgOrderValueMoM: number;
}

export const provinceData: ProvinceData[] = [
  { region: '华东', province: '杭州', amount: 2453590, amountMoM: 44, customers: 247, customersMoM: 93, avgOrderValue: 9934, avgOrderValueMoM: -25 },
  { region: '华东', province: '苏州', amount: 2622092, amountMoM: 52, customers: 259, customersMoM: 96, avgOrderValue: 10124, avgOrderValueMoM: -23 },
  { region: '华东', province: '合肥', amount: 1977254, amountMoM: 106, customers: 190, customersMoM: 164, avgOrderValue: 10407, avgOrderValueMoM: -22 },
  { region: '华东', province: '上海', amount: 1629743, amountMoM: 29, customers: 165, customersMoM: 57, avgOrderValue: 9877, avgOrderValueMoM: -18 },
  { region: '华东', province: '南京', amount: 1036529, amountMoM: 0, customers: 81, customersMoM: 0, avgOrderValue: 12797, avgOrderValueMoM: 0 },
  { region: '华南', province: '广州', amount: 2806402, amountMoM: 228, customers: 254, customersMoM: 243, avgOrderValue: 11049, avgOrderValueMoM: -4 },
  { region: '华南', province: '深圳', amount: 421176, amountMoM: 148, customers: 41, customersMoM: 173, avgOrderValue: 10273, avgOrderValueMoM: -9 },
  { region: '华西北', province: '北京', amount: 1549098, amountMoM: 68, customers: 159, customersMoM: 118, avgOrderValue: 9743, avgOrderValueMoM: -23 },
  { region: '华西北', province: '成都', amount: 565211, amountMoM: 60, customers: 54, customersMoM: 46, avgOrderValue: 10467, avgOrderValueMoM: 10 },
  { region: '华西北', province: '重庆', amount: 424836, amountMoM: 173, customers: 43, customersMoM: 258, avgOrderValue: 9880, avgOrderValueMoM: -24 },
  { region: '华西北', province: '西安', amount: 668899, amountMoM: 162, customers: 47, customersMoM: 176, avgOrderValue: 14232, avgOrderValueMoM: -5 },
];

export const productData: ProductData[] = [
  { period: '6期', amount: 5243630, percentage: 32, amountMoM: 128, customers: 608, customersMoM: 178, avgOrderValue: 8624, avgOrderValueMoM: -18 },
  { period: '12期', amount: 7538080, percentage: 47, amountMoM: 93, customers: 642, customersMoM: 115, avgOrderValue: 11742, avgOrderValueMoM: -10 },
  { period: '18期', amount: 3373121, percentage: 21, amountMoM: 56, customers: 290, customersMoM: 97, avgOrderValue: 11631, avgOrderValueMoM: -21 },
];

export const monthlySummary: MonthlySummary = {
  amount: 16154830,
  customers: 1540,
  avgOrderValue: 10490,
  amountMoM: 93,
  customersMoM: 132,
  avgOrderValueMoM: -17,
};

export const monthlyTrend = [
  { month: '1月', amount: 12500000, customers: 1100 },
  { month: '2月', amount: 10800000, customers: 980 },
  { month: '3月', amount: 14200000, customers: 1250 },
  { month: '4月', amount: 17300000, customers: 1450 },
  { month: '5月', amount: 16154830, customers: 1540 },
];

export const regions = ['华东', '华南', '华西北'];

export const getRegionTotal = (region: string): number => {
  return provinceData
    .filter(item => item.region === region)
    .reduce((sum, item) => sum + item.amount, 0);
};
