cmake_minimum_required(VERSION 3.8)
project(mapping_cart_bringup)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(ament_cmake REQUIRED)
find_package(glim REQUIRED)

add_executable(glim_dump_to_ply
  src/glim_dump_to_ply.cpp
)
target_link_libraries(glim_dump_to_ply
  glim::glim
)

install(TARGETS glim_dump_to_ply
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY launch config urdf
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
