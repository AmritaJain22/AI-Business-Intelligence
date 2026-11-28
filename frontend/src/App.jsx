import { useEffect, useState, useRef } from "react";

import {
  LayoutDashboard,
  BarChart3,
  Users,
  BrainCircuit,
  TrendingUp,
  ShoppingCart,
  DollarSign,
  Activity,
  Package,
  Menu,
  RefreshCw,
  ShieldAlert,
  Search,
} from "lucide-react";

import {
  AreaChart,
  Area,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend,
  BarChart,
  Bar,
} from "recharts";

const API = "https://ai-business-intelligence-65dt.onrender.com";

const COLORS = [
  "#3B82F6",
  "#10B981",
  "#F59E0B",
  "#EF4444",
  "#8B5CF6",
  "#06B6D4",
];

const formatNumber = (value) =>
  Number(value || 0).toLocaleString("en-US");

const formatCurrency = (value) =>
  "$" +
  Number(value || 0).toLocaleString("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });

function App() {
  const [activePage, setActivePage] = useState("Overview");
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const [backendStatus, setBackendStatus] = useState("Checking...");

  const [kpis, setKpis] = useState(null);
  const [monthlyRevenue, setMonthlyRevenue] = useState([]);
  const [topCategories, setTopCategories] = useState([]);
  const [customerSegments, setCustomerSegments] = useState({});

  // Customer Retention states
  const [retentionSummary, setRetentionSummary] = useState(null);
  const [retentionCustomers, setRetentionCustomers] = useState([]);
  const [retentionLoading, setRetentionLoading] = useState(false);
  const [retentionError, setRetentionError] = useState("");
  const [retentionSearch, setRetentionSearch] = useState("");
  const [retentionFilter, setRetentionFilter] = useState("All");
  const [currentPage, setCurrentPage] = useState(1);
const [selectedCustomer, setSelectedCustomer] = useState(null);
const rowsPerPage = 10;

  // Sales Forecast states
  const [forecastData, setForecastData] = useState([]);
  const [forecastLoading, setForecastLoading] = useState(false);
  const [forecastError, setForecastError] = useState("");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Fetch all dashboard data
  const fetchDashboardData = async () => {
    setLoading(true);
    setError("");

    try {
      const [healthRes, kpiRes, revenueRes, categoryRes, segmentRes] =
        await Promise.all([
          fetch(`${API}/health`),
          fetch(`${API}/api/kpis`),
          fetch(`${API}/api/monthly-revenue`),
          fetch(`${API}/api/top-categories`),
          fetch(`${API}/api/customer-segments`),
        ]);

      if (!healthRes.ok)
        throw new Error("Backend is not responding");

      setBackendStatus("Connected");

      if (!kpiRes.ok) throw new Error("KPI API error");
      if (!revenueRes.ok) throw new Error("Revenue API error");
      if (!categoryRes.ok) throw new Error("Category API error");
      if (!segmentRes.ok) throw new Error("Customer Segments API error");

      const kpiData = await kpiRes.json();
      const revenueData = await revenueRes.json();
      const categoryData = await categoryRes.json();
      const segmentData = await segmentRes.json();

      setKpis(kpiData);

      setMonthlyRevenue(
        Array.isArray(revenueData)
          ? revenueData
          : revenueData.data || []
      );

      setTopCategories(
        Array.isArray(categoryData)
          ? categoryData
          : categoryData.categories || []
      );

      setCustomerSegments(segmentData.segments || {});
    } catch (err) {
      console.error("Dashboard error:", err);
      setBackendStatus("Disconnected");
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  // Fetch Customer Retention data
  const fetchRetentionData = async () => {
    setRetentionLoading(true);
    setRetentionError("");

    try {
      const [summaryRes, customersRes] = await Promise.all([
        fetch(`${API}/api/retention-summary`),
        fetch(`${API}/api/retention-recommendations?limit=1000&offset=0`),
      ]);

      if (!summaryRes.ok)
        throw new Error("Retention summary API error");

      if (!customersRes.ok)
        throw new Error("Retention recommendations API error");

      const summaryData = await summaryRes.json();
      const customersData = await customersRes.json();

      setRetentionSummary(summaryData);
      setRetentionCustomers(customersData.customers || []);
    } catch (err) {
      console.error("Retention dashboard error:", err);
      setRetentionError(err.message);
    } finally {
      setRetentionLoading(false);
    }
  };

  useEffect(() => {
    fetchRetentionData();
  }, []);

  // Fetch Sales Forecast data
  const fetchForecastData = async () => {
    setForecastLoading(true);
    setForecastError("");

    try {
      const response = await fetch(`${API}/api/sales-forecast`);

      if (!response.ok) {
        throw new Error("Sales Forecast API error");
      }

      const data = await response.json();

      setForecastData(
        Array.isArray(data) ? data : data.forecast || []
      );
    } catch (err) {
      console.error("Forecast error:", err);
      setForecastError(err.message);
    } finally {
      setForecastLoading(false);
    }
  };

  useEffect(() => {
    fetchForecastData();
  }, []);

  // KPI cards
  const kpiCards = [
    {
      title: "Total Revenue",
      value: kpis ? formatCurrency(kpis.total_revenue) : "--",
      icon: DollarSign,
      color: "text-green-400",
    },
    {
      title: "Total Orders",
      value: kpis ? formatNumber(kpis.total_orders) : "--",
      icon: ShoppingCart,
      color: "text-blue-400",
    },
    {
      title: "Total Customers",
      value: kpis ? formatNumber(kpis.total_customers) : "--",
      icon: Users,
      color: "text-purple-400",
    },
    {
      title: "Average Order Value",
      value: kpis ? formatCurrency(kpis.average_order_value) : "--",
      icon: Activity,
      color: "text-orange-400",
    },
  ];

  // Customer segment chart data
  const customerSegmentData = Object.entries(customerSegments).map(
    ([name, value]) => ({
      name,
      value: Number(value),
    })
  );

  const totalSegmentedCustomers = customerSegmentData.reduce(
    (sum, item) => sum + item.value,
    0
  );

  const largestSegment = [...customerSegmentData].sort(
    (a, b) => b.value - a.value
  )[0];

  // Sidebar menu
  const menuItems = [
    { name: "Overview", icon: LayoutDashboard },
    { name: "Sales Analytics", icon: BarChart3 },
    { name: "Customers", icon: Users },
    { name: "Customer Retention", icon: ShieldAlert },
    { name: "Predictions", icon: TrendingUp },
    { name: "AI Copilot", icon: BrainCircuit },
  ];

  // Reusable card
  const Card = ({ children, className = "" }) => (
    <div
      className={`bg-[#111c32] border border-slate-800 rounded-xl p-6 ${className}`}
    >
      {children}
    </div>
  );

  // Page heading
  const PageHeading = ({ title, subtitle }) => (
    <div className="mb-7">
      <h1 className="text-2xl font-bold text-white">{title}</h1>
      <p className="text-slate-400 mt-2">{subtitle}</p>
    </div>
  );

  // Overview page
  const Overview = () => (
    <>
      <PageHeading
        title="Business Overview"
        subtitle="Monitor your business performance and key metrics."
      />

      {error && (
        <div className="mb-5 bg-red-500/10 border border-red-500/30 text-red-300 p-4 rounded-lg">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5 mb-7">
        {kpiCards.map((card) => {
          const Icon = card.icon;

          return (
            <Card key={card.title}>
              <div className="flex justify-between items-center">
                <div>
                  <p className="text-slate-400 text-sm">
                    {card.title}
                  </p>

                  <h2 className="text-xl font-bold text-white mt-3">
                    {loading ? "Loading..." : card.value}
                  </h2>
                </div>

                <div className="p-3 bg-slate-800 rounded-lg">
                  <Icon size={24} className={card.color} />
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
        <Card className="xl:col-span-2">
          <h2 className="text-lg font-semibold text-white mb-5">
            Monthly Revenue
          </h2>

          <div className="h-80">
            {monthlyRevenue.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={monthlyRevenue}>
                  <defs>
                    <linearGradient
                      id="revenueGradient"
                      x1="0"
                      y1="0"
                      x2="0"
                      y2="1"
                    >
                      <stop
                        offset="5%"
                        stopColor="#3B82F6"
                        stopOpacity={0.4}
                      />

                      <stop
                        offset="95%"
                        stopColor="#3B82F6"
                        stopOpacity={0}
                      />
                    </linearGradient>
                  </defs>

                  <CartesianGrid
                    strokeDasharray="3 3"
                    stroke="#263449"
                  />

                  <XAxis dataKey="month" stroke="#94A3B8" />
                  <YAxis stroke="#94A3B8" />

                  <Tooltip />

                  <Area
                    type="monotone"
                    dataKey="revenue"
                    stroke="#3B82F6"
                    fill="url(#revenueGradient)"
                    strokeWidth={3}
                  />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-slate-400">
                {loading
                  ? "Loading revenue..."
                  : "No revenue data available"}
              </div>
            )}
          </div>
        </Card>
                <Card>
          <h2 className="text-lg font-semibold text-white mb-5">
            Backend Status
          </h2>

          <div className="flex items-center gap-3">
            <span
              className={`w-3 h-3 rounded-full ${
                backendStatus === "Connected"
                  ? "bg-green-400"
                  : "bg-red-400"
              }`}
            />

            <span className="text-white">{backendStatus}</span>
          </div>

          <button
            onClick={fetchDashboardData}
            className="mt-6 flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg"
          >
            <RefreshCw size={16} />
            Refresh Data
          </button>
        </Card>
      </div>

      <Card className="mt-6">
        <h2 className="text-lg font-semibold text-white mb-5">
          Top Product Categories
        </h2>

        <CategoryTable data={topCategories} />
      </Card>
    </>
  );

  // Category table
  const CategoryTable = ({ data }) => (
    <div className="overflow-x-auto">
      {data.length === 0 ? (
        <p className="text-slate-400">No category data available.</p>
      ) : (
        <table className="w-full text-left">
          <thead>
            <tr className="text-slate-400 border-b border-slate-700">
              <th className="py-3">Category</th>
              <th className="py-3">Revenue</th>
            </tr>
          </thead>

          <tbody>
            {data.slice(0, 10).map((item, index) => (
              <tr
                key={index}
                className="border-b border-slate-800 text-slate-300"
              >
                <td className="py-3">
                  {item.category ||
                    item.product_category_name ||
                    "Unknown"}
                </td>

                <td className="py-3 font-medium text-white">
                  {formatCurrency(
                    item.revenue ??
                      item.total_revenue ??
                      item.sales
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );

  // Sales Analytics page
  const SalesAnalytics = () => (
    <>
      <PageHeading
        title="Sales Analytics"
        subtitle="Analyze historical revenue and forecast future sales using Prophet."
      />

      {/* Historical Revenue */}
      <Card className="mb-6">
        <h2 className="text-lg font-semibold text-white mb-5">
          Historical Monthly Revenue
        </h2>

        <div className="h-96">
          {monthlyRevenue.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={monthlyRevenue}>
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#263449"
                />

                <XAxis dataKey="month" stroke="#94A3B8" />
                <YAxis stroke="#94A3B8" />

                <Tooltip />

                <Area
                  type="monotone"
                  dataKey="revenue"
                  name="Historical Revenue"
                  stroke="#3B82F6"
                  fill="#3B82F6"
                  fillOpacity={0.2}
                  strokeWidth={3}
                />
              </AreaChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-slate-400">
              No historical revenue data available.
            </p>
          )}
        </div>
      </Card>

      {/* Sales Forecast */}
      <Card className="mb-6">
        <div className="flex flex-col sm:flex-row justify-between gap-4 mb-5">
          <div>
            <h2 className="text-lg font-semibold text-white">
              AI Sales Forecasting
            </h2>

            <p className="text-sm text-slate-400 mt-1">
              Next 6 months revenue prediction using Prophet.
            </p>
          </div>

          <button
            onClick={fetchForecastData}
            disabled={forecastLoading}
            className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 px-4 py-2 rounded-lg text-white text-sm"
          >
            <RefreshCw size={16} className="inline mr-2" />
            {forecastLoading ? "Loading..." : "Refresh Forecast"}
          </button>
        </div>

        {forecastError && (
          <div className="mb-4 rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-red-300">
            {forecastError}
          </div>
        )}

        {forecastLoading ? (
          <p className="text-slate-400">
            Loading sales forecast...
          </p>
        ) : forecastData.length > 0 ? (
          <>
            {/* Forecast Graph */}
            <div className="h-96">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={forecastData}>
                  <CartesianGrid
                    strokeDasharray="3 3"
                    stroke="#263449"
                  />

                  <XAxis
                    dataKey="ds"
                    stroke="#94A3B8"
                    tickFormatter={(value) =>
                      new Date(value).toLocaleDateString("en-US", {
                        month: "short",
                        year: "numeric",
                        timeZone: "UTC",
                      })
                    }
                  />

                  <YAxis stroke="#94A3B8" />

                  <Tooltip
                    formatter={(value) => formatCurrency(value)}
                    labelFormatter={(value) =>
                      new Date(value).toLocaleDateString("en-US", {
                        month: "long",
                        year: "numeric",
                        timeZone: "UTC",
                      })
                    }
                  />

                  <Legend />

                  <Area
                    type="monotone"
                    dataKey="yhat_upper"
                    name="Upper Prediction Bound"
                    stroke="#10B981"
                    fill="#10B981"
                    fillOpacity={0.08}
                  />

                  <Area
                    type="monotone"
                    dataKey="yhat_lower"
                    name="Lower Prediction Bound"
                    stroke="#F59E0B"
                    fill="#F59E0B"
                    fillOpacity={0.08}
                  />

                  <Area
                    type="monotone"
                    dataKey="yhat"
                    name="Predicted Revenue"
                    stroke="#3B82F6"
                    fill="#3B82F6"
                    fillOpacity={0.25}
                    strokeWidth={3}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>

            {/* Forecast Table */}
            <h3 className="text-lg font-semibold text-white mt-8 mb-4">
              Monthly Sales Predictions
            </h3>

            <div className="overflow-x-auto">
              <table className="w-full text-left min-w-[700px]">
                <thead>
                  <tr className="border-b border-slate-700 text-slate-400">
                    <th className="py-3">Month</th>
                    <th className="py-3">Predicted Revenue</th>
                    <th className="py-3">Lower Bound</th>
                    <th className="py-3">Upper Bound</th>
                  </tr>
                </thead>

                <tbody>
                  {forecastData.map((item, index) => (
                    <tr
                      key={index}
                      className="border-b border-slate-800 text-slate-300"
                    >
                      <td className="py-3">
                        {new Date(item.ds).toLocaleDateString(
                          "en-US",
                          {
                            month: "long",
                            year: "numeric",
                            timeZone: "UTC",
                          }
                        )}
                      </td>

                      <td className="py-3 text-blue-400 font-semibold">
                        {formatCurrency(item.yhat)}
                      </td>

                      <td className="py-3">
                        {formatCurrency(item.yhat_lower)}
                      </td>

                      <td className="py-3">
                        {formatCurrency(item.yhat_upper)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        ) : (
          <p className="text-slate-400">
            No forecast data available.
          </p>
        )}
      </Card>

      {/* Product Categories */}
      <Card>
        <h2 className="text-lg font-semibold text-white mb-5">
          Top 10 Product Categories
        </h2>

        <CategoryTable data={topCategories} />
      </Card>
    </>
  );
    // Customers page
  const Customers = () => (
    <>
      <PageHeading
        title="Customer Intelligence"
        subtitle="Understand customer behaviour through RFM segmentation."
      />

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-5 mb-6">
        <Card>
          <p className="text-slate-400 text-sm">
            Segmented Customers
          </p>

          <h2 className="text-2xl font-bold text-white mt-3">
            {formatNumber(totalSegmentedCustomers)}
          </h2>
        </Card>

        <Card>
          <p className="text-slate-400 text-sm">
            Total Segments
          </p>

          <h2 className="text-2xl font-bold text-white mt-3">
            {customerSegmentData.length}
          </h2>
        </Card>

        <Card>
          <p className="text-slate-400 text-sm">
            Largest Segment
          </p>

          <h2 className="text-xl font-bold text-white mt-3">
            {largestSegment?.name || "N/A"}
          </h2>
        </Card>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        <Card>
          <h2 className="text-lg font-semibold text-white mb-5">
            Customer Segment Distribution
          </h2>

          <div className="h-80">
            {customerSegmentData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={customerSegmentData}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    outerRadius={105}
                    label
                  >
                    {customerSegmentData.map((entry, index) => (
                      <Cell
                        key={entry.name}
                        fill={COLORS[index % COLORS.length]}
                      />
                    ))}
                  </Pie>

                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-slate-400">
                {loading
                  ? "Loading customer segments..."
                  : "No customer segment data found."}
              </div>
            )}
          </div>
        </Card>

        <Card>
          <h2 className="text-lg font-semibold text-white mb-5">
            Segment Breakdown
          </h2>

          {customerSegmentData.length > 0 ? (
            <div className="space-y-6">
              {customerSegmentData
                .sort((a, b) => b.value - a.value)
                .map((segment, index) => {
                  const percentage =
                    totalSegmentedCustomers > 0
                      ? (segment.value / totalSegmentedCustomers) * 100
                      : 0;

                  return (
                    <div key={segment.name}>
                      <div className="flex justify-between mb-2">
                        <span className="text-slate-300">
                          {segment.name}
                        </span>

                        <span className="text-white font-medium">
                          {formatNumber(segment.value)}
                        </span>
                      </div>

                      <div className="w-full bg-slate-800 rounded-full h-2">
                        <div
                          className="h-2 rounded-full"
                          style={{
                            width: `${percentage}%`,
                            backgroundColor: COLORS[index % COLORS.length],
                          }}
                        />
                      </div>

                      <p className="text-xs text-slate-500 mt-1">
                        {percentage.toFixed(2)}%
                      </p>
                    </div>
                  );
                })}
            </div>
          ) : (
            <p className="text-slate-400">
              Customer segment information is not available.
            </p>
          )}
        </Card>
      </div>
    </>
  );

  // Customer Retention page
  const CustomerRetention = () => {
    const cards = [
      {
        title: "High Risk",
        value: retentionSummary?.high_risk,
        color: "text-red-400",
      },
      {
        title: "Medium Risk",
        value: retentionSummary?.medium_risk,
        color: "text-orange-400",
      },
      {
        title: "Low Risk",
        value: retentionSummary?.low_risk,
        color: "text-yellow-300",
      },
      {
        title: "Active / Loyal",
        value: retentionSummary?.active_loyal,
        color: "text-green-400",
      },
    ];

    const chartData = [
      { name: "High Risk", value: retentionSummary?.high_risk || 0 },
      { name: "Medium Risk", value: retentionSummary?.medium_risk || 0 },
      { name: "Low Risk", value: retentionSummary?.low_risk || 0 },
      { name: "Active/Loyal", value: retentionSummary?.active_loyal || 0 },
    ];

    const filtered = retentionCustomers.filter(
      (c) =>
        c.customer_id?.toLowerCase().includes(retentionSearch.toLowerCase()) &&
        (retentionFilter === "All" ||
          c.retention_risk === retentionFilter)
    );
    const totalPages = Math.ceil(filtered.length / rowsPerPage);
    const startIndex = (currentPage - 1) * rowsPerPage;
    const paginatedCustomers = filtered.slice(
      startIndex,
      startIndex + rowsPerPage
    );

    const exportToCSV = () => {
  const headers = [
    "Customer ID",
    "Customer Segment",
    "Recency",
    "Retention Risk",
    "Recommended Action",
  ];

  const rows = filtered.map((c) => [
    c.customer_id,
    c.customer_segment,
    c.recency,
    c.retention_risk,
    c.retention_recommendation,
  ]);

  const csvContent = [
    headers,
    ...rows,
  ]
    .map((row) =>
      row
        .map((value) => `"${String(value ?? "").replace(/"/g, '""')}"`)
        .join(",")
    )
    .join("\n");

  const blob = new Blob([csvContent], {
    type: "text/csv;charset=utf-8;",
  });

  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");

  link.href = url;
  link.download = "customer_retention_report.csv";
  link.click();

  URL.revokeObjectURL(url);
};

    const badge = (risk) => {
      if (risk === "High Risk")
        return "bg-red-500/15 text-red-300 border-red-500/30";

      if (risk === "Medium Risk")
        return "bg-orange-500/15 text-orange-300 border-orange-500/30";

      if (risk === "Low Risk")
        return "bg-yellow-500/15 text-yellow-200 border-yellow-500/30";

      return "bg-green-500/15 text-green-300 border-green-500/30";
    };

    return (
      <>
        <PageHeading
          title="Customer Retention"
          subtitle="Monitor customer risk levels and recommended retention actions."
        />

        {retentionError && (
          <div className="mb-5 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-red-300">
            {retentionError}

            <button
              onClick={fetchRetentionData}
              className="ml-3 underline"
            >
              Retry
            </button>
          </div>
        )}

        <div className="mb-6 flex items-center justify-between gap-3">
          <p className="text-sm text-slate-400">
            {retentionSummary
              ? `${formatNumber(retentionSummary.total_customers)} customers analysed`
              : "Loading retention data..."}
          </p>

          <button
            onClick={fetchRetentionData}
            className="flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700"
          >
            <RefreshCw size={16} />
            Refresh
          </button>
        </div>

        <div className="mb-6 grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
          {cards.map((card) => (
            <Card key={card.title}>
              <p className="text-sm text-slate-400">
                {card.title}
              </p>

              <h2 className={`mt-3 text-2xl font-bold ${card.color}`}>
                {retentionLoading ? "Loading..." : formatNumber(card.value)}
              </h2>
            </Card>
          ))}
        </div>

        <div className="mb-6 grid grid-cols-1 gap-5 xl:grid-cols-2">
          <Card>
            <h2 className="mb-5 text-lg font-semibold text-white">
              Retention Risk Distribution
            </h2>

            <div className="h-80">
              {chartData.some((x) => x.value > 0) ? (
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={chartData}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      outerRadius={105}
                      label
                    >
                      {chartData.map((entry, i) => (
                        <Cell
                          key={entry.name}
                          fill={
                            ["#EF4444", "#F59E0B", "#EAB308", "#10B981"][i]
                          }
                        />
                      ))}
                    </Pie>

                    <Tooltip />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex h-full items-center justify-center text-slate-400">
                  No retention data available
                </div>
              )}
            </div>
          </Card>

          <Card>
            <h2 className="mb-5 text-lg font-semibold text-white">
              Risk Category Overview
            </h2>

            <div className="space-y-6">
              {chartData.map((item, i) => {
                const total = retentionSummary?.total_customers || 0;
                const pct = total ? (item.value / total) * 100 : 0;

                return (
                  <div key={item.name}>
                    <div className="mb-2 flex justify-between text-sm">
                      <span className="text-slate-300">
                        {item.name}
                      </span>

                      <span className="text-white">
                        {formatNumber(item.value)} ({pct.toFixed(2)}%)
                      </span>
                    </div>

                    <div className="h-2 rounded-full bg-slate-800">
                      <div
                        className="h-2 rounded-full"
                        style={{
                          width: `${pct}%`,
                          backgroundColor: [
                            "#EF4444",
                            "#F59E0B",
                            "#EAB308",
                            "#10B981",
                          ][i],
                        }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </Card>
        </div>

        {/* Customer Recommendations Table */}
        <Card>
          <div className="mb-5 flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
            <div>
              <h2 className="text-lg font-semibold text-white">
                Customer Retention Recommendations
              </h2>

              <p className="mt-1 text-sm text-slate-400">
                Search by customer ID or filter by risk category.
              </p>
            </div>

            <div className="flex flex-col gap-3 sm:flex-row">
              <div className="flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-900 px-3">
                <Search size={17} className="text-slate-400" />

                <input
                  value={retentionSearch}
                  onChange={(e) => {
                    setRetentionSearch(e.target.value);
                    setCurrentPage(1);
                  }}
                  placeholder="Search customer ID"
                  className="w-full bg-transparent py-2 text-sm text-white outline-none placeholder:text-slate-500 sm:w-52"
                />
              </div>

              <select
                value={retentionFilter}
                onChange={(e) => {
                  setRetentionFilter(e.target.value);
                  setCurrentPage(1);
                }}
                className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white"
              >
                <option>All</option>
                <option>High Risk</option>
                <option>Medium Risk</option>
                <option>Low Risk</option>
                <option>Active/Loyal</option>
              </select>

              <button
                type="button"
                onClick={exportToCSV}
                disabled={filtered.length === 0}
                className="rounded-lg bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700 disabled:cursor-not-allowed disabled:opacity-50"
              >
                Export CSV
              </button>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full min-w-[950px] text-left">
              <thead>
                <tr className="border-b border-slate-700 text-sm text-slate-400">
                  <th className="px-4 py-4">Customer ID</th>
                  <th className="px-4 py-4">Segment</th>
                  <th className="px-4 py-4">Recency</th>
                  <th className="px-4 py-4">Risk</th>
                  <th className="px-4 py-4">Recommended Action</th>
                </tr>
              </thead>

              <tbody>
                {paginatedCustomers.map((c) => (
                  <tr
                    key={c.customer_id}
                    onClick={() => setSelectedCustomer(c)}
                    title="Click to view customer details"
                    className="cursor-pointer border-b border-slate-800 text-sm text-slate-300 transition hover:bg-slate-800/60"
                  >
                    <td className="px-4 py-4 font-mono text-xs text-blue-300">
                      <span title={c.customer_id}>
                        {c.customer_id?.length > 16
                          ? `${c.customer_id.slice(0, 16)}...`
                          : c.customer_id}
                      </span>
                    </td>

                    <td className="px-4 py-4">{c.customer_segment}</td>

                    <td className="px-4 py-4">{c.recency} days</td>

                    <td className="px-4 py-4">
                      <span
                        className={`inline-block whitespace-nowrap rounded-full border px-2.5 py-1 text-xs ${badge(
                          c.retention_risk
                        )}`}
                      >
                        {c.retention_risk}
                      </span>
                    </td>

                    <td className="max-w-[340px] whitespace-normal px-4 py-4 leading-6">
                      {c.retention_recommendation}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>

            {!retentionLoading && filtered.length === 0 && (
              <p className="py-8 text-center text-slate-400">
                No customers match your search or filter.
              </p>
            )}
          </div>

          <div className="mt-5 flex flex-col gap-3 border-t border-slate-800 pt-4 sm:flex-row sm:items-center sm:justify-between">
            <p className="text-sm text-slate-400">
              Showing {filtered.length === 0 ? 0 : startIndex + 1}–
              {Math.min(startIndex + rowsPerPage, filtered.length)} of{" "}
              {formatNumber(filtered.length)} customers
            </p>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setCurrentPage((page) => Math.max(page - 1, 1))}
                disabled={currentPage === 1}
                className="rounded-lg border border-slate-700 px-3 py-2 text-sm text-white hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-40"
              >
                Previous
              </button>

              <span className="whitespace-nowrap text-sm text-slate-400">
                Page {currentPage} of {Math.max(totalPages, 1)}
              </span>

              <button
                type="button"
                onClick={() =>
                  setCurrentPage((page) => Math.min(page + 1, totalPages))
                }
                disabled={currentPage >= totalPages || totalPages === 0}
                className="rounded-lg border border-slate-700 px-3 py-2 text-sm text-white hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-40"
              >
                Next
              </button>
            </div>
          </div>

          {selectedCustomer && (
            <div
              className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4"
              onClick={() => setSelectedCustomer(null)}
            >
              <div
                className="w-full max-w-lg rounded-2xl border border-slate-700 bg-[#111c32] p-6 shadow-2xl"
                onClick={(event) => event.stopPropagation()}
              >
                <div className="mb-5 flex items-center justify-between gap-4">
                  <h3 className="text-lg font-semibold text-white">
                    Customer Details
                  </h3>
                  <button
                    type="button"
                    onClick={() => setSelectedCustomer(null)}
                    aria-label="Close customer details"
                    className="rounded-lg px-2 py-1 text-slate-400 hover:bg-slate-800 hover:text-white"
                  >
                    ✕
                  </button>
                </div>

                <div className="space-y-4 text-sm">
                  <div>
                    <p className="mb-1 text-slate-400">Customer ID</p>
                    <p className="break-all font-mono text-white">
                      {selectedCustomer.customer_id}
                    </p>
                  </div>

                  <div>
                    <p className="mb-1 text-slate-400">Customer Segment</p>
                    <p className="text-white">
                      {selectedCustomer.customer_segment}
                    </p>
                  </div>

                  <div>
                    <p className="mb-1 text-slate-400">Days Since Last Purchase</p>
                    <p className="text-white">
                      {selectedCustomer.recency} days
                    </p>
                  </div>

                  <div>
                    <p className="mb-2 text-slate-400">Retention Risk</p>
                    <span
                      className={`inline-block rounded-full border px-3 py-1 ${badge(
                        selectedCustomer.retention_risk
                      )}`}
                    >
                      {selectedCustomer.retention_risk}
                    </span>
                  </div>

                  <div>
                    <p className="mb-1 text-slate-400">Recommended Action</p>
                    <p className="leading-6 text-white">
                      {selectedCustomer.retention_recommendation}
                    </p>
                  </div>
                </div>

                <button
                  type="button"
                  onClick={() => setSelectedCustomer(null)}
                  className="mt-6 w-full rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
                >
                  Close
                </button>
              </div>
            </div>
          )}
        </Card>
      </>
    );
  };
    // Predictions page
  const Predictions = () => {
    const [selectedPrediction, setSelectedPrediction] = useState("sales");
    const [anomalyData, setAnomalyData] = useState(null);
    const [whatIfData, setWhatIfData] = useState(null);
    const [predictionLoading, setPredictionLoading] = useState(false);
    const [predictionError, setPredictionError] = useState("");
    const [discountPercent, setDiscountPercent] = useState(10);
    const [orderGrowthPercent, setOrderGrowthPercent] = useState(15);
    const [anomalySearch, setAnomalySearch] = useState("");
    const [anomalyPage, setAnomalyPage] = useState(1);
    const anomalyRowsPerPage = 10;

    const loadPredictionData = async (type) => {
      setSelectedPrediction(type);
      setPredictionError("");
      if (type !== "anomalies" && type !== "whatif") return;
      if (type === "whatif") return;

      setPredictionLoading(true);
      try {
        // The API allows up to 100 records per request. Fetch every page
        // so search, pagination and CSV export cover the complete dataset.
        const firstResponse = await fetch(`${API}/api/anomalies?limit=100&offset=0`);
        if (!firstResponse.ok) {
          throw new Error(`Anomaly detection API returned ${firstResponse.status}`);
        }

        const firstPage = await firstResponse.json();
        const allAnomalies = [...(firstPage.anomalies || [])];
        const total = Number(firstPage.total_records ?? firstPage.total_anomalies ?? allAnomalies.length);

        for (let offset = allAnomalies.length; offset < total; offset += 100) {
          const response = await fetch(`${API}/api/anomalies?limit=100&offset=${offset}`);
          if (!response.ok) {
            throw new Error(`Unable to load anomaly records at offset ${offset}`);
          }
          const pageData = await response.json();
          allAnomalies.push(...(pageData.anomalies || []));
        }

        setAnomalyData({
          ...firstPage,
          total_anomalies: Number(firstPage.total_anomalies ?? total),
          total_records: total,
          anomalies: allAnomalies,
        });
        setAnomalyPage(1);
      } catch (err) {
        setPredictionError(err.message || "Unable to load prediction data.");
      } finally {
        setPredictionLoading(false);
      }
    };

    const exportAnomaliesToCSV = () => {
      const rows = anomalyData?.anomalies || [];
      if (!rows.length) return;

      const headers = Object.keys(rows[0]);
      const csvContent = [
        headers,
        ...rows.map((row) => headers.map((header) => row[header])),
      ]
        .map((row) =>
          row
            .map((value) => `"${String(value ?? "").replace(/"/g, '""')}"`)
            .join(",")
        )
        .join("\n");

      const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = "anomaly_detection_report.csv";
      link.click();
      URL.revokeObjectURL(url);
    };

    // Send the current slider values to FastAPI and use its response in the UI.
    useEffect(() => {
      if (selectedPrediction !== "whatif") return;

      const controller = new AbortController();
      const loadWhatIf = async () => {
        setPredictionLoading(true);
        setPredictionError("");
        try {
          const params = new URLSearchParams({
            discount: String(discountPercent),
            growth: String(orderGrowthPercent),
          });
          const response = await fetch(`${API}/api/what-if?${params.toString()}`, {
            signal: controller.signal,
          });
          if (!response.ok) {
            const errorBody = await response.json().catch(() => ({}));
            throw new Error(errorBody.detail || `What-If API returned ${response.status}`);
          }
          const data = await response.json();
          setWhatIfData(data);
        } catch (err) {
          if (err.name !== "AbortError") {
            setPredictionError(err.message || "Unable to load What-If scenario.");
          }
        } finally {
          if (!controller.signal.aborted) setPredictionLoading(false);
        }
      };

      loadWhatIf();
      return () => controller.abort();
    }, [selectedPrediction, discountPercent, orderGrowthPercent]);

    const findArray = (value) => {
      if (Array.isArray(value)) return value;
      if (value && typeof value === "object") {
        for (const [key, child] of Object.entries(value)) {
          if (Array.isArray(child) && child.length && typeof child[0] === "object") return child;
        }
      }
      return [];
    };

    const anomalyRows = Array.isArray(anomalyData?.anomalies) ? anomalyData.anomalies : findArray(anomalyData);
    const filteredAnomalyRows = anomalyRows.filter((row) =>
      String(row.order_id || "").toLowerCase().includes(anomalySearch.toLowerCase())
    );
    const anomalyTotalPages = Math.ceil(filteredAnomalyRows.length / anomalyRowsPerPage);
    const anomalyStartIndex = (anomalyPage - 1) * anomalyRowsPerPage;
    const paginatedAnomalyRows = filteredAnomalyRows.slice(
      anomalyStartIndex,
      anomalyStartIndex + anomalyRowsPerPage
    );
    const averageAnomalyPayment = anomalyRows.length
      ? anomalyRows.reduce((sum, row) => sum + Number(row.total_payment || 0), 0) / anomalyRows.length
      : 0;
    const highestDeliveryDays = anomalyRows.length
      ? Math.max(...anomalyRows.map((row) => Number(row.delivery_days || 0)))
      : 0;
    const baselineRevenue = Number(whatIfData?.baseline_revenue ?? kpis?.total_revenue ?? 0);
    const simulatedRevenue = Number(whatIfData?.projected_revenue ?? 0);
    const revenueChange = baselineRevenue
      ? ((simulatedRevenue - baselineRevenue) / baselineRevenue) * 100
      : 0;

    const predictionCards = [
      { id: "sales", title: "Sales Forecasting", description: "View the next six months of revenue forecasts.", icon: TrendingUp, color: "text-blue-400", hint: "Prophet time-series forecast" },
      { id: "retention", title: "Customer Retention Risk", description: "Review customers grouped by retention risk.", icon: Users, color: "text-purple-400", hint: "Rule-based risk analysis" },
      { id: "anomalies", title: "Anomaly Detection", description: "Inspect unusual orders and transaction patterns.", icon: Activity, color: "text-orange-400", hint: "Isolation Forest results" },
      { id: "whatif", title: "What-If Simulation", description: "Change discount and order-growth assumptions.", icon: Package, color: "text-green-400", hint: "Scenario calculator" },
    ];

    const detailTitle = predictionCards.find((item) => item.id === selectedPrediction)?.title;

    return (
      <>
        <PageHeading title="Business Predictions" subtitle="Explore sales forecasts, customer retention risk, anomalies and business scenarios." />

        <div className="mb-6 grid grid-cols-1 gap-5 md:grid-cols-2">
          {predictionCards.map((item) => {
            const Icon = item.icon;
            const active = selectedPrediction === item.id;
            return (
              <button key={item.id} type="button" onClick={() => loadPredictionData(item.id)}
                className={`rounded-xl border p-6 text-left transition hover:-translate-y-0.5 hover:border-blue-500 hover:bg-slate-800/70 ${active ? "border-blue-500 bg-blue-600/10" : "border-slate-800 bg-[#111c32]"}`}>
                <Icon className={`${item.color} mb-4`} size={30} />
                <h2 className="text-lg font-semibold text-white">{item.title}</h2>
                <p className="mt-2 text-slate-400">{item.description}</p>
                <p className="mt-4 text-xs text-slate-500">{item.hint} · Click to view details →</p>
              </button>
            );
          })}
        </div>

        <Card>
          <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-xl font-semibold text-white">{detailTitle}</h2>
              <p className="mt-1 text-sm text-slate-400">Detailed results and interactive analysis</p>
            </div>
            {(selectedPrediction === "anomalies" || selectedPrediction === "whatif") && (
              <button type="button" onClick={() => loadPredictionData(selectedPrediction)} disabled={predictionLoading}
                className="rounded-lg bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700 disabled:opacity-50">
                {predictionLoading ? "Loading..." : "Refresh results"}
              </button>
            )}
          </div>

          {predictionError && <div className="mb-4 rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">{predictionError}</div>}

          {selectedPrediction === "sales" && (
            <>
              {forecastError && <p className="mb-3 text-sm text-red-300">{forecastError}</p>}
              {forecastLoading ? <p className="py-10 text-center text-slate-400">Loading forecast...</p> : forecastData.length ? (
                <>
                  <div className="mb-4 grid grid-cols-1 gap-4 sm:grid-cols-3">
                    <div className="rounded-lg bg-slate-900 p-4"><p className="text-sm text-slate-400">Forecast periods</p><p className="mt-2 text-2xl font-bold text-white">{forecastData.length}</p></div>
                    <div className="rounded-lg bg-slate-900 p-4"><p className="text-sm text-slate-400">Average predicted revenue</p><p className="mt-2 text-xl font-bold text-blue-300">{formatCurrency(forecastData.reduce((sum, row) => sum + Number(row.yhat || 0), 0) / forecastData.length)}</p></div>
                    <div className="rounded-lg bg-slate-900 p-4"><p className="text-sm text-slate-400">Forecast method</p><p className="mt-2 text-xl font-bold text-white">Prophet</p></div>
                  </div>
                  <div className="h-80"><ResponsiveContainer width="100%" height="100%"><AreaChart data={forecastData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#263449" /><XAxis dataKey="ds" stroke="#94A3B8" tickFormatter={(v) => new Date(v).toLocaleDateString("en-US", { month: "short", year: "numeric", timeZone: "UTC" })} /><YAxis stroke="#94A3B8" /><Tooltip formatter={(v) => formatCurrency(v)} labelFormatter={(v) => new Date(v).toLocaleDateString("en-US", { month: "long", year: "numeric", timeZone: "UTC" })} />
                    <Area type="monotone" dataKey="yhat_upper" name="Upper range" stroke="#10B981" fill="#10B981" fillOpacity={0.08} /><Area type="monotone" dataKey="yhat_lower" name="Lower range" stroke="#F59E0B" fill="#F59E0B" fillOpacity={0.08} /><Area type="monotone" dataKey="yhat" name="Predicted revenue" stroke="#3B82F6" fill="#3B82F6" fillOpacity={0.2} strokeWidth={3} />
                  </AreaChart></ResponsiveContainer></div>
                  <div className="mt-6 overflow-x-auto"><table className="w-full min-w-[600px] text-left text-sm"><thead><tr className="border-b border-slate-700 text-slate-400"><th className="px-3 py-3">Month</th><th className="px-3 py-3">Forecast</th><th className="px-3 py-3">Lower range</th><th className="px-3 py-3">Upper range</th></tr></thead><tbody>{forecastData.map((row, i) => <tr key={i} className="border-b border-slate-800 text-slate-300"><td className="px-3 py-3">{new Date(row.ds).toLocaleDateString("en-US", { month: "long", year: "numeric", timeZone: "UTC" })}</td><td className="px-3 py-3 font-semibold text-blue-300">{formatCurrency(row.yhat)}</td><td className="px-3 py-3">{formatCurrency(row.yhat_lower)}</td><td className="px-3 py-3">{formatCurrency(row.yhat_upper)}</td></tr>)}</tbody></table></div>
                  <p className="mt-4 text-xs text-slate-500">Forecasts are estimates based on historical data, not guaranteed future revenue.</p>
                </>
              ) : <p className="py-10 text-center text-slate-400">No forecast data available. Check the Sales Forecast API.</p>}
            </>
          )}

          {selectedPrediction === "retention" && (
            <>
              {retentionSummary ? <>
                <div className="mb-5 grid grid-cols-2 gap-4 xl:grid-cols-4">{[
                  ["High Risk", retentionSummary.high_risk, "text-red-400"], ["Medium Risk", retentionSummary.medium_risk, "text-orange-300"], ["Low Risk", retentionSummary.low_risk, "text-yellow-300"], ["Active / Loyal", retentionSummary.active_loyal, "text-green-400"]
                ].map(([label, value, color]) => <div key={label} className="rounded-lg bg-slate-900 p-4"><p className="text-sm text-slate-400">{label}</p><p className={`mt-2 text-2xl font-bold ${color}`}>{formatNumber(value)}</p></div>)}</div>
                <div className="h-80"><ResponsiveContainer width="100%" height="100%"><BarChart data={[{name:"High Risk", value:retentionSummary.high_risk || 0},{name:"Medium Risk",value:retentionSummary.medium_risk || 0},{name:"Low Risk",value:retentionSummary.low_risk || 0},{name:"Active/Loyal",value:retentionSummary.active_loyal || 0}]}><CartesianGrid strokeDasharray="3 3" stroke="#263449"/><XAxis dataKey="name" stroke="#94A3B8"/><YAxis stroke="#94A3B8"/><Tooltip/><Bar dataKey="value" name="Customers" fill="#3B82F6" radius={[6,6,0,0]}/></BarChart></ResponsiveContainer></div>
                <p className="mt-4 text-xs text-slate-500">These categories come from the project's rule-based retention risk analysis; they are not ML-generated churn probabilities.</p>
                <button type="button" onClick={() => setActivePage("Customer Retention")} className="mt-4 rounded-lg bg-blue-600 px-4 py-2 text-sm text-white hover:bg-blue-700">Open customer recommendations</button>
              </> : <p className="py-10 text-center text-slate-400">Retention summary is not available yet.</p>}
            </>
          )}

          {selectedPrediction === "anomalies" && (
            predictionLoading ? (
              <p className="py-10 text-center text-slate-400">Loading all anomaly records...</p>
            ) : anomalyData ? (
              <>
                <div className="mb-5 grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                  <div className="rounded-lg bg-slate-900 p-4">
                    <p className="text-sm text-slate-400">Total anomalies</p>
                    <p className="mt-2 text-2xl font-bold text-orange-300">{formatNumber(anomalyData.total_anomalies)}</p>
                  </div>
                  <div className="rounded-lg bg-slate-900 p-4">
                    <p className="text-sm text-slate-400">Records loaded</p>
                    <p className="mt-2 text-2xl font-bold text-white">{formatNumber(anomalyRows.length)}</p>
                  </div>
                  <div className="rounded-lg bg-slate-900 p-4">
                    <p className="text-sm text-slate-400">Average anomaly payment</p>
                    <p className="mt-2 text-xl font-bold text-blue-300">{formatCurrency(averageAnomalyPayment)}</p>
                  </div>
                  <div className="rounded-lg bg-slate-900 p-4">
                    <p className="text-sm text-slate-400">Highest delivery delay</p>
                    <p className="mt-2 text-2xl font-bold text-red-300">{formatNumber(highestDeliveryDays)} days</p>
                  </div>
                </div>

                <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                  <div className="flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-900 px-3">
                    <Search size={17} className="text-slate-400" />
                    <input
                      value={anomalySearch}
                      onChange={(event) => {
                        setAnomalySearch(event.target.value);
                        setAnomalyPage(1);
                      }}
                      placeholder="Search by Order ID"
                      className="w-full bg-transparent py-2 text-sm text-white outline-none placeholder:text-slate-500 sm:w-64"
                    />
                  </div>
                  <button
                    type="button"
                    onClick={exportAnomaliesToCSV}
                    disabled={!anomalyRows.length}
                    className="rounded-lg bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700 disabled:opacity-50"
                  >
                    Export all anomalies CSV
                  </button>
                </div>

                {paginatedAnomalyRows.length > 0 ? (
                  <div className="overflow-x-auto">
                    <table className="w-full min-w-[850px] text-left text-sm">
                      <thead>
                        <tr className="border-b border-slate-700 text-slate-400">
                          <th className="px-3 py-3">Order ID</th>
                          <th className="px-3 py-3">Total Payment</th>
                          <th className="px-3 py-3">Total Items</th>
                          <th className="px-3 py-3">Delivery Days</th>
                          <th className="px-3 py-3">Anomaly</th>
                          <th className="px-3 py-3">Status</th>
                        </tr>
                      </thead>
                      <tbody>
                        {paginatedAnomalyRows.map((row) => (
                          <tr key={row.order_id} className="border-b border-slate-800 text-slate-300 hover:bg-slate-800/40">
                            <td className="max-w-[280px] truncate px-3 py-3 font-mono text-xs text-blue-300" title={row.order_id}>{row.order_id}</td>
                            <td className="px-3 py-3">{formatCurrency(row.total_payment)}</td>
                            <td className="px-3 py-3">{formatNumber(row.total_items)}</td>
                            <td className="px-3 py-3">{formatNumber(row.delivery_days)}</td>
                            <td className="px-3 py-3">{row.anomaly}</td>
                            <td className="px-3 py-3"><span className="rounded-full border border-orange-500/30 bg-orange-500/10 px-2.5 py-1 text-xs text-orange-300">{row.anomaly_status}</span></td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <p className="py-8 text-center text-slate-400">No anomaly records match this Order ID.</p>
                )}

                <div className="mt-5 flex flex-col gap-3 border-t border-slate-800 pt-4 sm:flex-row sm:items-center sm:justify-between">
                  <p className="text-sm text-slate-400">
                    Showing {filteredAnomalyRows.length === 0 ? 0 : anomalyStartIndex + 1}–{Math.min(anomalyStartIndex + anomalyRowsPerPage, filteredAnomalyRows.length)} of {formatNumber(filteredAnomalyRows.length)} matching records
                  </p>
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => setAnomalyPage((page) => Math.max(page - 1, 1))}
                      disabled={anomalyPage === 1}
                      className="rounded-lg border border-slate-700 px-3 py-2 text-sm text-white disabled:cursor-not-allowed disabled:opacity-40"
                    >
                      Previous
                    </button>
                    <span className="whitespace-nowrap text-sm text-slate-400">
                      Page {anomalyPage} of {Math.max(anomalyTotalPages, 1)}
                    </span>
                    <button
                      type="button"
                      onClick={() => setAnomalyPage((page) => Math.min(page + 1, anomalyTotalPages))}
                      disabled={anomalyPage >= anomalyTotalPages || anomalyTotalPages === 0}
                      className="rounded-lg border border-slate-700 px-3 py-2 text-sm text-white disabled:cursor-not-allowed disabled:opacity-40"
                    >
                      Next
                    </button>
                  </div>
                </div>
                <p className="mt-4 text-xs text-slate-500">Isolation Forest flags unusual patterns; an anomaly does not automatically mean fraud.</p>
              </>
            ) : (
              <p className="py-10 text-center text-slate-400">Click Refresh results to load anomaly detection output.</p>
            )
          )}

          {selectedPrediction === "whatif" && (
            <>
              <div className="mb-5 grid grid-cols-1 gap-4 md:grid-cols-2"><div className="rounded-lg bg-slate-900 p-4"><div className="mb-3 flex justify-between"><label className="text-sm text-slate-300">Discount</label><span className="font-semibold text-white">{discountPercent}%</span></div><input type="range" min="0" max="50" value={discountPercent} onChange={(e)=>setDiscountPercent(Number(e.target.value))} className="w-full accent-blue-500"/><div className="mt-1 flex justify-between text-xs text-slate-500"><span>0%</span><span>50%</span></div></div><div className="rounded-lg bg-slate-900 p-4"><div className="mb-3 flex justify-between"><label className="text-sm text-slate-300">Expected order growth</label><span className="font-semibold text-white">{orderGrowthPercent}%</span></div><input type="range" min="0" max="100" value={orderGrowthPercent} onChange={(e)=>setOrderGrowthPercent(Number(e.target.value))} className="w-full accent-green-500"/><div className="mt-1 flex justify-between text-xs text-slate-500"><span>0%</span><span>100%</span></div></div></div>
              {predictionLoading && <p className="mb-3 text-sm text-blue-300">Calculating scenario from backend...</p>}
              {whatIfData && (
                <>
                  <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
                    <div className="rounded-lg border border-slate-800 bg-slate-900 p-4">
                      <p className="text-sm text-slate-400">Historical revenue baseline</p>
                      <p className="mt-2 text-xl font-bold text-white">{formatCurrency(whatIfData.baseline_revenue)}</p>
                    </div>
                    <div className="rounded-lg border border-slate-800 bg-slate-900 p-4">
                      <p className="text-sm text-slate-400">Scenario revenue estimate</p>
                      <p className="mt-2 text-xl font-bold text-green-300">{formatCurrency(whatIfData.projected_revenue)}</p>
                    </div>
                    <div className="rounded-lg border border-slate-800 bg-slate-900 p-4">
                      <p className="text-sm text-slate-400">Change vs baseline</p>
                      <p className={`mt-2 text-xl font-bold ${Number(whatIfData.revenue_change) >= 0 ? "text-green-300" : "text-red-300"}`}>
                        {Number(whatIfData.revenue_change) >= 0 ? "+" : ""}{formatCurrency(whatIfData.revenue_change)}
                      </p>
                      <p className={`mt-1 text-xs ${revenueChange >= 0 ? "text-green-300" : "text-red-300"}`}>{revenueChange >= 0 ? "+" : ""}{revenueChange.toFixed(2)}% vs baseline</p>
                    </div>
                  </div>
                  <div className="mt-4 rounded-lg border border-slate-800 bg-slate-900/70 p-4">
                    <h3 className="font-semibold text-white">Scenario assumptions</h3>
                    <p className="mt-2 text-sm text-slate-300">Discount applied: <span className="font-semibold text-white">{whatIfData.discount_percentage}%</span></p>
                    <p className="mt-1 text-sm text-slate-300">Expected order growth: <span className="font-semibold text-white">{whatIfData.order_growth_percentage}%</span></p>
                  </div>
                </>
              )}
              <p className="mt-4 text-xs text-slate-500">The backend estimates revenue by applying the selected discount and expected order growth to historical revenue. This is a scenario illustration, not a profit forecast or guaranteed outcome.</p>
            </>
          )}
        </Card>
      </>
    );
  };

 
// AI Copilot page
  const AICopilot = () => {
    const [messages, setMessages] = useState([
      {
        role: "assistant",
        content:
          "Hello! 👋 I am your AI Business Copilot. I can answer questions using your business data and suggest practical actions."
      }
    ]);

    const [input, setInput] = useState("");
    const [loading, setLoading] = useState(false);
    const chatEndRef = useRef(null);

    const suggestedQuestions = [
      "What is our total revenue?",
      "Which customer segment has the most customers?",
      "How many high-risk customers do we have?",
      "What percentage of customers are high risk?",
      "Suggest strategies to improve customer retention."
    ];

    useEffect(() => {
      chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [messages, loading]);

    const sendMessage = async (customQuestion) => {
      const userQuestion = (
        typeof customQuestion === "string" ? customQuestion : input
      ).trim();

      if (!userQuestion || loading) return;

      setMessages((prev) => [
        ...prev,
        { role: "user", content: userQuestion }
      ]);
      setInput("");
      setLoading(true);

      try {
        const response = await fetch(`${API}/api/ai-copilot`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ question: userQuestion })
        });

        if (!response.ok) {
          const errorText = await response.text();
          throw new Error(errorText || "AI Copilot request failed");
        }

        const data = await response.json();

        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            content: data.answer || "The AI returned an empty response."
          }
        ]);
      } catch (error) {
        console.error("AI Copilot Error:", error);
        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            content:
              "Sorry, I couldn't connect to the AI service. Please check that the FastAPI backend and Ollama are running, then try again."
          }
        ]);
      } finally {
        setLoading(false);
      }
    };

    const clearChat = () => {
      setMessages([
        {
          role: "assistant",
          content: "Chat cleared. What would you like to know about your business?"
        }
      ]);
      setInput("");
    };

    return (
      <>
        <PageHeading
          title="AI Business Copilot"
          subtitle="Ask questions about your business data and get insights."
        />

        <Card>
          {/* Header */}
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between mb-6">
            <div className="flex items-center gap-3">
              <BrainCircuit size={38} className="text-blue-400" />
              <div>
                <h2 className="text-xl font-bold text-white">
                  AI Business Assistant
                </h2>
                <p className="text-sm text-green-400 mt-1">
                  ● Local AI — Ollama Llama 3.2
                </p>
              </div>
            </div>

            <button
              type="button"
              onClick={clearChat}
              disabled={loading}
              className="rounded-lg bg-slate-800 px-4 py-2 text-sm text-slate-200 hover:bg-slate-700 disabled:opacity-50"
            >
              Clear Chat
            </button>
          </div>

          {/* Suggested questions */}
          <div className="mb-5">
            <p className="mb-3 text-sm text-slate-400">Suggested questions</p>
            <div className="flex flex-wrap gap-2">
              {suggestedQuestions.map((question) => (
                <button
                  key={question}
                  type="button"
                  onClick={() => sendMessage(question)}
                  disabled={loading}
                  className="rounded-lg border border-slate-700 px-3 py-2 text-left text-xs text-slate-300 transition hover:border-blue-500 hover:bg-blue-600/20 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {question}
                </button>
              ))}
            </div>
          </div>

          {/* Chat messages */}
          <div
            className="h-[450px] overflow-y-auto space-y-5 rounded-xl bg-slate-900 p-4 mb-5"
            aria-live="polite"
          >
            {messages.map((message, index) => (
              <div
                key={`${index}-${message.role}`}
                className={`flex ${
                  message.role === "user" ? "justify-end" : "justify-start"
                }`}
              >
                <div
                  className={`max-w-[90%] whitespace-pre-wrap break-words rounded-xl p-4 sm:max-w-[85%] ${
                    message.role === "user"
                      ? "bg-blue-600 text-white"
                      : "bg-slate-800 text-slate-200"
                  }`}
                >
                  <p className="mb-2 text-xs font-semibold opacity-70">
                    {message.role === "user" ? "You" : "AI Copilot"}
                  </p>
                  <p className="text-sm leading-7">{message.content}</p>
                </div>
              </div>
            ))}

            {loading && (
              <div className="flex justify-start">
                <div className="rounded-xl bg-slate-800 p-4 text-sm text-blue-300 animate-pulse">
                  AI Copilot is thinking...
                </div>
              </div>
            )}

            <div ref={chatEndRef} />
          </div>

          {/* Message input */}
          <form
            className="flex flex-col gap-3 sm:flex-row"
            onSubmit={(event) => {
              event.preventDefault();
              sendMessage();
            }}
          >
            <input
              type="text"
              value={input}
              onChange={(event) => setInput(event.target.value)}
              placeholder="Ask anything about your business..."
              disabled={loading}
              className="min-w-0 flex-1 rounded-lg border border-slate-700 bg-slate-900 px-4 py-3 text-white outline-none placeholder:text-slate-500 focus:border-blue-500 disabled:opacity-60"
            />

            <button
              type="submit"
              disabled={loading || !input.trim()}
              className="rounded-lg bg-blue-600 px-6 py-3 font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {loading ? "Thinking..." : "Send"}
            </button>
          </form>

          <p className="mt-4 text-xs text-slate-500">
            Powered by Ollama, Llama 3.2 and your local business datasets.
          </p>
        </Card>
      </>
    );
  };


  // Page selection
  const renderPage = () => {
    switch (activePage) {
      case "Overview":
        return <Overview />;

      case "Sales Analytics":
        return <SalesAnalytics />;

      case "Customers":
        return <Customers />;

      case "Customer Retention":
        return <CustomerRetention />;

      case "Predictions":
        return <Predictions />;

      case "AI Copilot":
        return <AICopilot />;

      default:
        return <Overview />;
    }
  };

  return (
    <div className="min-h-screen bg-[#080e1c] text-white flex">
      {/* Sidebar */}
      <aside
        className={`${
          sidebarOpen ? "w-60" : "w-20"
        } bg-[#0d1729] border-r border-slate-800 transition-all duration-300 p-5 flex flex-col`}
      >
        <div className="flex items-center justify-between mb-12">
          {sidebarOpen && (
            <h2 className="text-lg font-bold text-white">
              AI Business BI
            </h2>
          )}

          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="text-slate-400 hover:text-white"
          >
            <Menu size={22} />
          </button>
        </div>

        {sidebarOpen && (
          <p className="text-xs text-slate-500 mb-5">
            MAIN MENU
          </p>
        )}

        <nav className="space-y-2">
          {menuItems.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.name}
                onClick={() => setActivePage(item.name)}
                title={item.name}
                className={`w-full flex items-center gap-3 px-3 py-3 rounded-lg transition ${
                  activePage === item.name
                    ? "bg-blue-600 text-white"
                    : "text-slate-400 hover:bg-slate-800 hover:text-white"
                }`}
              >
                <Icon size={20} />

                {sidebarOpen && (
                  <span className="text-sm">{item.name}</span>
                )}
              </button>
            );
          })}
        </nav>

        <div className="mt-auto pt-6 border-t border-slate-800">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-full bg-blue-600 flex items-center justify-center font-bold">
              A
            </div>

            {sidebarOpen && (
              <div>
                <p className="text-sm font-semibold">Admin</p>

                <p className="text-xs text-slate-500">
                  Business Analyst
                </p>
              </div>
            )}
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 min-w-0">
        <header className="h-16 border-b border-slate-800 flex items-center justify-between px-6 lg:px-8">
          <h2 className="font-semibold text-white">
            {activePage}
          </h2>

          <div className="flex items-center gap-4">
            <span className="text-xs text-slate-400">
              {backendStatus}
            </span>

            <button
              onClick={fetchDashboardData}
              title="Refresh dashboard"
              className="text-slate-400 hover:text-white"
            >
              <RefreshCw size={18} />
            </button>
          </div>
        </header>

        <div className="p-6 lg:p-8">
          {renderPage()}
        </div>
      </main>
    </div>
  );
}

export default App;