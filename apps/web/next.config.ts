import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Standalone output keeps the Docker runtime image small (Prompt 1).
  output: "standalone",
};

export default nextConfig;
