plugins {
    alias(libs.plugins.android.application)
}

android {
    namespace = "uk.pocketpuck.frostpine"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.aistudio.slapshotpines.kpvxqr"
        minSdk = 24
        targetSdk = 36
        versionCode = 114
        versionName = "4.6.0-next"
    }

    signingConfigs {
        create("debugConfig") {
            storeFile = file("${rootDir}/debug.keystore")
            storePassword = "android"
            keyAlias = "androiddebugkey"
            keyPassword = "android"
        }
    }

    buildTypes {
        debug {
            signingConfig = signingConfigs.getByName("debugConfig")
        }
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("debugConfig")
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    buildFeatures {
        buildConfig = true
    }

    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1}"
        }
    }
}

dependencies {
    // Unused AndroidX / Compose / Coil / Serialization dependencies omitted to keep APK lean
    // implementation(libs.androidx.core.ktx)
    // implementation(libs.androidx.lifecycle.runtime.ktx)
    // implementation(libs.androidx.activity.compose)
    // implementation(libs.coil.compose)
    // implementation(libs.kotlinx.serialization.json)
}
