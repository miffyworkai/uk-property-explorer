import { SearchBar } from "@/components/search/SearchBar";
import { Building2, Zap, BarChart3, Map } from "lucide-react";

const features = [
  {
    icon: Building2,
    title: "Property Prices",
    description:
      "Explore Land Registry transaction data with full price history and appreciation metrics",
  },
  {
    icon: Zap,
    title: "EPC Ratings",
    description:
      "View Energy Performance Certificates with efficiency scores, costs, and building details",
  },
  {
    icon: Map,
    title: "Interactive Maps",
    description:
      "Visualize properties on the map with boundary overlays and area insights",
  },
  {
    icon: BarChart3,
    title: "Census Data",
    description:
      "Compare areas by education, employment, health, and infrastructure metrics",
  },
];

export default function HomePage() {
  return (
    <div className="flex flex-col">
      {/* Hero Section */}
      <section className="bg-gradient-to-b from-blue-600 to-blue-700 text-white">
        <div className="max-w-4xl mx-auto px-4 py-16 sm:py-24 text-center">
          <h1 className="text-4xl sm:text-5xl font-bold tracking-tight">
            UK Property Explorer
          </h1>
          <p className="mt-4 text-lg text-blue-100 max-w-2xl mx-auto">
            Search property prices, energy ratings, and area insights across
            England &amp; Wales
          </p>
          <div className="mt-8 max-w-xl mx-auto">
            <SearchBar size="large" />
          </div>
          <p className="mt-3 text-sm text-blue-200">
            Try a postcode like &quot;SW1A 1AA&quot; or an address
          </p>
        </div>
      </section>

      {/* Features */}
      <section className="max-w-6xl mx-auto px-4 py-16">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {features.map((feature) => {
            const Icon = feature.icon;
            return (
              <div
                key={feature.title}
                className="bg-white border border-gray-200 rounded-xl p-6"
              >
                <div className="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center mb-4">
                  <Icon className="w-5 h-5 text-blue-600" />
                </div>
                <h3 className="font-semibold text-gray-900">{feature.title}</h3>
                <p className="mt-2 text-sm text-gray-500">
                  {feature.description}
                </p>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}
