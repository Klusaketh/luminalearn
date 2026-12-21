"use client";

import React from "react";
import { ProtectedRoute } from "@/components/auth/ProtectedRoute";
import { useAuthStore } from "@/stores/useAuthStore";
import Classrooms from "@/components/Classrooms";
import { School } from "lucide-react";

export default function TeacherDashboardPage() {
  const { user } = useAuthStore();

  return (
    <ProtectedRoute allowedRoles={["teacher", "admin"]}>
      <div className="flex-1 text-slate-100 p-4 sm:p-6 lg:p-8 relative overflow-hidden font-sans flex flex-col">

        <div className="max-w-7xl mx-auto w-full space-y-8 relative z-10 flex-1">
          
          {/* Welcome Banner */}
          <div className="p-6 sm:p-8 rounded-2xl bg-gradient-to-r from-slate-900 via-purple-950/40 to-slate-900 border border-purple-500/30 shadow-2xl flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
            <div className="space-y-2">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-purple-500/10 border border-purple-500/20 text-purple-400 text-xs font-semibold">
                <School className="w-3.5 h-3.5" />
                Educator Portal Dashboard
              </div>
              <h1 className="font-display leading-tight text-white text-3xl sm:text-5xl">
                Welcome, <span className="bg-gradient-to-r from-purple-400 to-indigo-400 bg-clip-text text-transparent">{user?.full_name || "Educator"}</span>!
              </h1>
              <p className="text-xs sm:text-sm text-slate-400 max-w-2xl">
                Assign quiz topics and see which skills need more practice.
              </p>
            </div>

            <div className="flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-900 border border-slate-800 text-xs text-purple-400 font-mono">
              <span>Role: Educator</span>
            </div>
          </div>

          <Classrooms teacher />
        </div>
      </div>
    </ProtectedRoute>
  );
}
