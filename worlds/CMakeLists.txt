cmake_minimum_required(VERSION 3.8)
project(worlds)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY agri
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
