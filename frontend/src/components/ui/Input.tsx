import React, { InputHTMLAttributes, forwardRef } from "react";

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ label, error, className = "", ...props }, ref) => {
    return (
      <div className="w-full">
        {label && (
          <label className="block text-sm font-medium text-brand-textPrimary mb-1.5">
            {label}
          </label>
        )}
        <input
          ref={ref}
          className={`w-full px-3.5 py-2.5 rounded-lg border border-brand-border bg-white text-brand-textPrimary text-base transition-colors placeholder:text-brand-textMuted focus:outline-none focus:border-brand-primary focus:ring-1 focus:ring-brand-primary ${
            error ? "border-brand-danger focus:border-brand-danger focus:ring-brand-danger" : ""
          } ${className}`}
          {...props}
        />
        {error && (
          <p className="text-xs text-brand-danger mt-1 font-medium">{error}</p>
        )}
      </div>
    );
  }
);

Input.displayName = "Input";
export default Input;
