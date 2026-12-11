cmake_minimum_required(VERSION 3.8)
project(fwd)

find_package(ament_cmake REQUIRED)
find_package(hardware_interface REQUIRED)
find_package(pluginlib REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_lifecycle REQUIRED)

install(
  DIRECTORY launch rviz urdf ros2_control config world
  DESTINATION share/${PROJECT_NAME}
)

# plugin description file
pluginlib_export_plugin_description_file(hardware_interface fwd.xml)

# INSTALL
install(
  #DIRECTORY hardware/include/ #means indirectly there is pkgname
  DIRECTORY include/${PROJECT_NAME}/
  DESTINATION include/${PROJECT_NAME}/
)

## COMPILE
add_library(
  fwd #means plugin name
  SHARED
  src/diffbot_system.cpp #means where it is
)

target_include_directories(fwd PUBLIC
$<BUILD_INTERFACE:${PROJECT_SOURCE_DIR}/include>
$<INSTALL_INTERFACE:include>
)

target_link_libraries(fwd PUBLIC #fwd pluginname
  hardware_interface::hardware_interface #mentioned in the header file
  pluginlib::pluginlib
  rclcpp::rclcpp
  rclcpp_lifecycle::rclcpp_lifecycle
)

install(TARGETS fwd #install complied plugin
  EXPORT fwd #fwd plugin name
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION bin
)

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(view_urdf_xacro test/test_view_urdf.py)
  ament_add_pytest_test(default_urdf_xacro test/test_default_urdf.py)
  ament_add_pytest_test(custom_urdf_xacro test/test_custom_urdf.py)
  ament_add_pytest_test(gz_urdf_xacro test/test_gz_urdf.py)
  
  # Integration (launch) tests
  find_package(ament_cmake_ros REQUIRED)
  find_package(launch_testing_ament_cmake REQUIRED)
  
  function(add_ros_isolated_launch_test path)
    set(RUNNER "${ament_cmake_ros_DIR}/run_test_isolated.py")
    add_launch_test("${path}" RUNNER "${RUNNER}" ${ARGN})
  endfunction()
  add_ros_isolated_launch_test(test/test_view_launch.py)
  add_ros_isolated_launch_test(test/test_default_launch.py)
  add_ros_isolated_launch_test(test/test_custom_launch.py)
  add_ros_isolated_launch_test(test/test_gz_launch.py)

endif()


ament_package()
