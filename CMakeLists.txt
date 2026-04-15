cmake_minimum_required(VERSION 3.16)
project(MysteryCards VERSION 0.1 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 6.8 REQUIRED COMPONENTS Core Gui Qml Quick QuickControls2)
qt_standard_project_setup(REQUIRES 6.8)

# ── Sources ─────────────────────────────────────────────────────────────────
set(SOURCES
    src/main.cpp
    src/core/ComparisonEngine.cpp
    src/core/LevelConfig.cpp
    src/core/CardDeck.cpp
    src/core/PairSelector.cpp
    src/core/GameSession.cpp
)

qt_add_executable(MysteryCards ${SOURCES})


# ── QML Module ───────────────────────────────────────────────────────────────
# Strip the src/qml/ prefix so all QML types are flat inside the module URI,
# matching the resource paths the QML engine expects.
set_source_files_properties(src/qml/Colors.qml PROPERTIES
    QT_QML_SINGLETON_TYPE TRUE
    QT_RESOURCE_ALIAS     Colors.qml)
set_source_files_properties(src/qml/Main.qml                   PROPERTIES QT_RESOURCE_ALIAS Main.qml)
set_source_files_properties(src/qml/screens/GameScreen.qml     PROPERTIES QT_RESOURCE_ALIAS GameScreen.qml)
set_source_files_properties(src/qml/screens/GameOverScreen.qml PROPERTIES QT_RESOURCE_ALIAS GameOverScreen.qml)
set_source_files_properties(src/qml/screens/MasteryScreen.qml  PROPERTIES QT_RESOURCE_ALIAS MasteryScreen.qml)
set_source_files_properties(src/qml/components/CardView.qml    PROPERTIES QT_RESOURCE_ALIAS CardView.qml)
set_source_files_properties(src/qml/components/HUD.qml         PROPERTIES QT_RESOURCE_ALIAS HUD.qml)
set_source_files_properties(src/qml/components/ControlBar.qml  PROPERTIES QT_RESOURCE_ALIAS ControlBar.qml)
qt_add_qml_module(MysteryCards
    URI MysteryCards
    VERSION 1.0
    QML_FILES
        src/qml/Colors.qml
        src/qml/Main.qml
        src/qml/screens/GameScreen.qml
        src/qml/screens/GameOverScreen.qml
        src/qml/screens/MasteryScreen.qml
        src/qml/components/CardView.qml
        src/qml/components/HUD.qml
        src/qml/components/ControlBar.qml
)

# ── Data resources ────────────────────────────────────────────────────────────
set_source_files_properties(
    resources/data/all_cards_v3.csv PROPERTIES QT_RESOURCE_ALIAS "all_cards_v3.csv"
)
set_source_files_properties(
    resources/data/levels.json PROPERTIES QT_RESOURCE_ALIAS "levels.json"
)
qt_add_resources(MysteryCards "gamedata"
    PREFIX "/data"
    FILES
        resources/data/all_cards_v3.csv
        resources/data/levels.json
)

# ── Image resources ───────────────────────────────────────────────────────────
# GLOB so newly-dropped images are picked up after re-running cmake.
file(GLOB CARD_IMAGES "resources/images/*.jpg")
if(CARD_IMAGES)
    qt_add_resources(MysteryCards "cardimages"
        PREFIX "/images"
        BASE   "resources/images"
        FILES  ${CARD_IMAGES}
    )
endif()

# ── Include paths ─────────────────────────────────────────────────────────────
target_include_directories(MysteryCards PRIVATE src/core)

# ── Link ──────────────────────────────────────────────────────────────────────
target_link_libraries(MysteryCards PRIVATE
    Qt6::Core
    Qt6::Gui
    Qt6::Qml
    Qt6::Quick
    Qt6::QuickControls2
)

# ── Platform settings ─────────────────────────────────────────────────────────
set_target_properties(MysteryCards PROPERTIES
    MACOSX_BUNDLE TRUE
    WIN32_EXECUTABLE TRUE
)

# WebAssembly memory — enough for 250-card deck + image cache
# Use Qt target properties so Qt doesn't append its own 50MB default afterward
if(CMAKE_SYSTEM_NAME STREQUAL "Emscripten")
    set_target_properties(MysteryCards PROPERTIES
        QT_WASM_INITIAL_MEMORY "268435456"   # 256 MB
        QT_WASM_MAXIMUM_MEMORY "754974720"   # 720 MB
    )
endif()
