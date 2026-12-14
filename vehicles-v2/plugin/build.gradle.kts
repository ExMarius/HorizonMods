plugins {
    java
}

group = "ro.horizonv2"
version = "0.1.0-SNAPSHOT"

repositories {
    mavenCentral()
    maven("https://repo.papermc.io/repository/maven-public/")
}

dependencies {
    compileOnly("io.papermc.paper:paper-api:1.21.4-R0.1-SNAPSHOT")
    // Optional at runtime (softdepend in plugin.yml); present at build time so the
    // BetterModel backend compiles against the real API.
    compileOnly("io.github.toxicity188:bettermodel-bukkit-api:2.2.0")
}

java {
    toolchain.languageVersion.set(JavaLanguageVersion.of(21))
}

tasks.withType<JavaCompile>().configureEach {
    options.encoding = "UTF-8"
    options.release.set(21)
}

tasks.jar {
    archiveBaseName.set("HorizonVehiclesV2")
}
