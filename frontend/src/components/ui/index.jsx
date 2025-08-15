
import React from 'react';

// Card
export function Card({ children }) {
  return <div className="bg-white rounded-xl shadow p-4">{children}</div>;
}
export function CardContent({ children, className }) {
  return <div className={className}>{children}</div>;
}

// Input
export function Input(props) {
  return <input className="border px-3 py-2 rounded w-full" {...props} />;
}

// Button
export function Button({ children, onClick, variant = "default" }) {
  const base = "px-4 py-2 rounded text-white";
  const styles = {
    default: "bg-blue-600 hover:bg-blue-700",
    destructive: "bg-red-600 hover:bg-red-700",
  };
  return (
    <button onClick={onClick} className={`${base} ${styles[variant]}`}>
      {children}
    </button>
  );
}

// Textarea
export function Textarea(props) {
  return <textarea className="border px-3 py-2 rounded w-full" rows="4" {...props} />;
}

// Select
export function Select({ value, onValueChange, children }) {
  return (
    <select
      value={value}
      onChange={(e) => onValueChange(e.target.value)}
      className="border px-3 py-2 rounded w-full"
    >
      {children}
    </select>
  );
}

export function SelectItem({ value, children }) {
  return <option value={value}>{children}</option>;
}

export function SelectContent({ children }) {
  return <>{children}</>;
}

// Label
export function Label({ children }) {
  return <label className="font-semibold block mb-1">{children}</label>;
}
