import React, { SelectHTMLAttributes, forwardRef } from "react";

interface Option {
  value: string;
  label: string;
}

interface SelectProps extends SelectHTMLAttributes<HTMLSelectElement> {
  label?: string;
  options: Option[];
  error?: string;
}

export const Select = forwardRef<HTMLSelectElement, SelectProps>(
  ({ label, options, error, className = "", ...props }, ref) => {
    return (
      <div className="w-full">
        {label && (
          <label className="block text-sm font-medium text-brand-textPrimary mb-1.5">
            {label}
          </label>
        )}
        <select
          ref={ref}
          className={`w-full px-3.5 py-2.5 rounded-lg border border-brand-border bg-white text-brand-textPrimary text-base transition-colors focus:outline-none focus:border-brand-primary focus:ring-1 focus:ring-brand-primary ${
            error ? "border-brand-danger focus:border-brand-danger focus:ring-brand-danger" : ""
          } ${className}`}
          {...props}
        >
          {options.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
        {error && (
          <p className="text-xs text-brand-danger mt-1 font-medium">{error}</p>
        )}
      </div>
    );
  }
);

Select.displayName = "Select";
export default Select;
