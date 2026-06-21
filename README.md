# 月度销售成交汇总分析仪表板

基于React + TypeScript构建的企业级销售数据分析仪表板，实现对多个城市和区域的销售数据可视化分析。

## 📊 项目概述

该项目是一个专业的数据分析师作品集项目，展示了对销售数据的深度分析能力。

## 🎯 核心功能

- **数据概览**：成交金额、成交客户数、客单价三大核心指标实时监控
- **区域分析**：华东、华南、华西北三大区域对比分析
- **城市级数据**：11个主要城市的详细销售数据
- **产品分析**：6期、12期、18期产品销售占比与趋势分析
- **趋势可视化**：月度销售趋势、区域占比可视化

## 🛠️ 技术栈

- React 18 + TypeScript
- Vite 构建工具
- Tailwind CSS 3
- Recharts 图表库
- Lucide React 图标库

## 📁 项目结构

```
sales-dashboard/
├── src/
│   ├── components/       # React组件
│   ├── data/            # 数据模型和模拟数据
│   ├── App.tsx          # 主应用组件
│   ├── main.tsx         # 入口文件
│   └── index.css        # 全局样式
├── index.html           # HTML模板
├── package.json         # 项目依赖
├── vite.config.ts       # Vite配置
├── tsconfig.json        # TypeScript配置
└── tailwind.config.js   # Tailwind配置
```

## 🚀 快速开始

```bash
# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 构建生产版本
npm run build
```

## 📈 数据亮点

| 指标 | 数值 | 月环比 |
|------|------|--------|
| 成交金额 | ¥16,154,830 | +93% |
| 成交客户数 | 1,540 | +132% |
| 客单价 | ¥10,490 | -17% |

## 📄 License

MIT