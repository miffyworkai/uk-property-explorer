import Link from "next/link";
import { Building2 } from "lucide-react";
import type { PropertySummary } from "@/lib/types";
import { PROPERTY_TYPE_LABELS } from "@/lib/constants";

interface PropertyCardProps {
  property: PropertySummary;
}

export function PropertyCard({ property }: PropertyCardProps) {
  return (
    <Link
      href={`/properties/${property.id}`}
      className="block bg-white border border-gray-200 rounded-lg p-4 hover:border-blue-300 hover:shadow-sm transition-all"
    >
      <div className="flex items-start gap-3">
        <div className="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center shrink-0">
          <Building2 className="w-5 h-5 text-blue-600" />
        </div>
        <div className="min-w-0 flex-1">
          <p className="text-sm font-medium text-gray-900 truncate">
            {property.full_address}
          </p>
          <div className="flex items-center gap-2 mt-1">
            {property.postcode && (
              <span className="text-xs font-mono text-gray-500">
                {property.postcode}
              </span>
            )}
            {property.property_type && (
              <span className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded">
                {PROPERTY_TYPE_LABELS[property.property_type] ||
                  property.property_type}
              </span>
            )}
          </div>
          {(property.town || property.county) && (
            <p className="text-xs text-gray-400 mt-1">
              {[property.town, property.county].filter(Boolean).join(", ")}
            </p>
          )}
        </div>
      </div>
    </Link>
  );
}
