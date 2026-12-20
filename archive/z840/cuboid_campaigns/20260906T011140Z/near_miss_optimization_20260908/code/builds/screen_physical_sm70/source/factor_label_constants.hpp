#pragma once
#include <cstdint>
namespace factor_label {
template<unsigned Q> struct Layout;
inline constexpr unsigned kBlobBytes=2313499u;
inline constexpr char kBlobSHA256[]="ab9e2d591a00b566e504069679f4be0938bec2fca8e852d7a7035d768882509a";
template<> struct Layout<257> { static constexpr unsigned header_offset=0u, map_offset=16u, table_offset=273u, classes=65u, table_bytes=47905u; };
template<> struct Layout<521> { static constexpr unsigned header_offset=48178u, map_offset=48194u, table_offset=48715u, classes=131u, table_bytes=383306u; };
template<> struct Layout<701> { static constexpr unsigned header_offset=432021u, map_offset=432037u, table_offset=432738u, classes=176u, table_bytes=924176u; };
template<> struct Layout<709> { static constexpr unsigned header_offset=1356914u, map_offset=1356930u, table_offset=1357639u, classes=178u, table_bytes=955860u; };
} // namespace factor_label
