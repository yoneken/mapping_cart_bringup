#include <filesystem>
#include <fstream>
#include <iostream>
#include <string>

#include <glim/mapping/global_mapping.hpp>
#include <glim/util/config.hpp>
#include <gtsam_points/types/point_cloud.hpp>

namespace {

void print_usage(const char* argv0) {
  std::cerr << "Usage: " << argv0 << " <glim_dump_dir> <output.ply> [--no-intensity]\n";
}

bool write_ply(const std::string& path, const gtsam_points::PointCloud& points, const bool write_intensity) {
  std::ofstream ofs(path, std::ios::binary);
  if (!ofs) {
    std::cerr << "failed to open output file: " << path << "\n";
    return false;
  }

  const bool has_intensity = write_intensity && points.has_intensities();

  ofs << "ply\n";
  ofs << "format binary_little_endian 1.0\n";
  ofs << "element vertex " << points.size() << "\n";
  ofs << "property float x\n";
  ofs << "property float y\n";
  ofs << "property float z\n";
  if (has_intensity) {
    ofs << "property float intensity\n";
  }
  ofs << "end_header\n";

  for (size_t i = 0; i < points.size(); ++i) {
    const float xyz[3] = {
      static_cast<float>(points.points[i].x()),
      static_cast<float>(points.points[i].y()),
      static_cast<float>(points.points[i].z()),
    };
    ofs.write(reinterpret_cast<const char*>(xyz), sizeof(xyz));

    if (has_intensity) {
      const float intensity = static_cast<float>(points.intensities[i]);
      ofs.write(reinterpret_cast<const char*>(&intensity), sizeof(intensity));
    }
  }

  return static_cast<bool>(ofs);
}

}  // namespace

int main(int argc, char** argv) {
  if (argc < 3 || argc > 4) {
    print_usage(argv[0]);
    return 2;
  }

  const std::string dump_dir = argv[1];
  const std::string output_ply = argv[2];
  const bool write_intensity = argc < 4 || std::string(argv[3]) != "--no-intensity";

  if (!std::filesystem::exists(dump_dir + "/graph.txt")) {
    std::cerr << "graph.txt was not found in dump directory: " << dump_dir << "\n";
    return 2;
  }

  const std::string config_dir = dump_dir + "/config";
  if (std::filesystem::exists(config_dir + "/config.json")) {
    glim::GlobalConfig::instance(config_dir, true);
  } else {
    glim::GlobalConfig::instance();
    std::cerr << "warning: dump config was not found. Using default GLIM config.\n";
  }

  glim::GlobalMappingParams params;
  params.enable_optimization = false;
  glim::GlobalMapping global_mapping(params);

  if (!global_mapping.load(dump_dir)) {
    std::cerr << "failed to load GLIM dump: " << dump_dir << "\n";
    return 1;
  }

  const auto points = global_mapping.export_points();
  if (!points || !points->has_points() || points->size() == 0) {
    std::cerr << "no points were exported from dump: " << dump_dir << "\n";
    return 1;
  }

  const auto parent = std::filesystem::path(output_ply).parent_path();
  if (!parent.empty()) {
    std::filesystem::create_directories(parent);
  }

  if (!write_ply(output_ply, *points, write_intensity)) {
    return 1;
  }

  std::cout << "wrote " << points->size() << " points to " << output_ply << "\n";
  return 0;
}