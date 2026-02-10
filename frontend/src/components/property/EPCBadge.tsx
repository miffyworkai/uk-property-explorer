import { EPC_RATING_COLORS } from "@/lib/constants";

interface EPCBadgeProps {
  rating: string | null | undefined;
  size?: "sm" | "md" | "lg";
}

export function EPCBadge({ rating, size = "md" }: EPCBadgeProps) {
  if (!rating) return null;

  const color = EPC_RATING_COLORS[rating.toUpperCase()] || "#9ca3af";
  const sizeClasses = {
    sm: "w-6 h-6 text-xs",
    md: "w-8 h-8 text-sm",
    lg: "w-10 h-10 text-base",
  };

  return (
    <div
      className={`${sizeClasses[size]} rounded-md flex items-center justify-center font-bold text-white`}
      style={{ backgroundColor: color }}
      title={`EPC Rating: ${rating}`}
    >
      {rating.toUpperCase()}
    </div>
  );
}
