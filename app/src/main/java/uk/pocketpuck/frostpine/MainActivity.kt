package uk.pocketpuck.frostpine

import android.annotation.SuppressLint
import android.app.Activity
import android.app.ActivityManager
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import android.view.InputDevice
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import android.webkit.JavascriptInterface
import android.webkit.WebResourceRequest
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.window.OnBackInvokedCallback
import android.window.OnBackInvokedDispatcher
import android.view.WindowInsets
import android.view.WindowInsetsController
import org.json.JSONObject
import java.io.BufferedReader
import java.io.InputStreamReader
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * Native Kotlin host for Slapshot Pines Next (4.6.0-next).
 * Provides:
 * - Authentic 3.16.2 isometric WebView engine with locked #102B37 immersion & cutout support
 * - Durable native Android SharedPreferences save mirror (PocketPuckStorage)
 * - Zero-permission Storage Access Framework (SAF) JSON backup export & import
 * - Bluetooth / USB hardware gamepad routing (stick + A/X/B/Y/L1/R1/START)
 * - Native haptic feedback, host exit, predictive back, and audio pause/resume
 */
class MainActivity : Activity() {
    companion object {
        private const val ASSET_PREFIX = "file:///android_asset/"
        private const val ENTRY_URL = ASSET_PREFIX + "index.html"
        private const val BACKGROUND_COLOR = 0xFF102B37.toInt()
        private const val SAVE_PREFS = "slapshot_pines_v4_saves"
        private const val REQ_EXPORT_BACKUP = 4001
        private const val REQ_IMPORT_BACKUP = 4002
    }

    private var rink: WebView? = null
    private var haptics: HapticBridge? = null
    private var host: HostBridge? = null
    private var storage: StorageBridge? = null
    private var backCallback: OnBackInvokedCallback? = null
    private var pendingExportJson: String? = null

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            val attrs = window.attributes
            attrs.layoutInDisplayCutoutMode =
                WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
            window.attributes = attrs
        }

        haptics = HapticBridge(this)
        host = HostBridge(this)
        storage = StorageBridge(this)

        val webView = WebView(this).apply {
            setBackgroundColor(BACKGROUND_COLOR)
            overScrollMode = View.OVER_SCROLL_NEVER
            isHorizontalScrollBarEnabled = false
            isVerticalScrollBarEnabled = false
            isHapticFeedbackEnabled = false
            isLongClickable = false
            setOnLongClickListener { true }
            addJavascriptInterface(haptics!!, "PocketPuckHaptics")
            addJavascriptInterface(host!!, "PocketPuckHost")
            addJavascriptInterface(storage!!, "PocketPuckStorage")

            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                setRendererPriorityPolicy(WebView.RENDERER_PRIORITY_IMPORTANT, true)
            }

            settings.apply {
                javaScriptEnabled = true
                domStorageEnabled = true
                allowFileAccess = false
                allowContentAccess = false
                blockNetworkLoads = true
                setSupportZoom(false)
                builtInZoomControls = false
                displayZoomControls = false
                useWideViewPort = false
                loadWithOverviewMode = false
                setGeolocationEnabled(false)
                @Suppress("DEPRECATION")
                databaseEnabled = false
                textZoom = 100
                mediaPlaybackRequiresUserGesture = false
                cacheMode = WebSettings.LOAD_NO_CACHE
            }

            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(
                    view: WebView?,
                    request: WebResourceRequest?
                ): Boolean {
                    val url = request?.url?.toString() ?: ""
                    return !url.startsWith(ASSET_PREFIX)
                }

                override fun onPageFinished(view: WebView?, url: String?) {
                    super.onPageFinished(view, url)
                    applyImmersiveMode()
                }
            }
        }

        rink = webView
        setContentView(webView)
        applyImmersiveMode()
        registerBackHandler()
        webView.loadUrl(ENTRY_URL)
    }

    // --- Hardware Gamepad / Bluetooth Controller Routing ---

    override fun onGenericMotionEvent(event: MotionEvent): Boolean {
        val isJoystick = (event.source and InputDevice.SOURCE_JOYSTICK) == InputDevice.SOURCE_JOYSTICK
        if (isJoystick && event.action == MotionEvent.ACTION_MOVE) {
            val x = event.getAxisValue(MotionEvent.AXIS_X)
            val y = event.getAxisValue(MotionEvent.AXIS_Y)
            val hx = event.getAxisValue(MotionEvent.AXIS_HAT_X)
            val hy = event.getAxisValue(MotionEvent.AXIS_HAT_Y)
            val finalX = if (kotlin.math.abs(x) >= 0.08f) x else hx
            val finalY = if (kotlin.math.abs(y) >= 0.08f) y else hy
            val r2 = event.getAxisValue(MotionEvent.AXIS_RTRIGGER)
            val js = String.format(
                Locale.US,
                "if(window.SlapshotGamepad){window.SlapshotGamepad.axis(%.3f,%.3f,%.3f);}",
                finalX.coerceIn(-1f, 1f),
                finalY.coerceIn(-1f, 1f),
                r2.coerceIn(0f, 1f)
            )
            rink?.evaluateJavascript(js, null)
            return true
        }
        return super.onGenericMotionEvent(event)
    }

    override fun onKeyDown(keyCode: Int, event: KeyEvent): Boolean {
        if (event.repeatCount > 0) return true
        val mapped = mapGamepadKey(keyCode)
        if (mapped != null) {
            rink?.evaluateJavascript(
                "if(window.SlapshotGamepad){window.SlapshotGamepad.button('$mapped',true);}",
                null
            )
            return true
        }
        return super.onKeyDown(keyCode, event)
    }

    override fun onKeyUp(keyCode: Int, event: KeyEvent): Boolean {
        val mapped = mapGamepadKey(keyCode)
        if (mapped != null) {
            rink?.evaluateJavascript(
                "if(window.SlapshotGamepad){window.SlapshotGamepad.button('$mapped',false);}",
                null
            )
            return true
        }
        return super.onKeyUp(keyCode, event)
    }

    private fun mapGamepadKey(keyCode: Int): String? = when (keyCode) {
        KeyEvent.KEYCODE_BUTTON_A -> "pass"
        KeyEvent.KEYCODE_BUTTON_X -> "shoot"
        KeyEvent.KEYCODE_BUTTON_B, KeyEvent.KEYCODE_BUTTON_R1 -> "sprint"
        KeyEvent.KEYCODE_BUTTON_Y, KeyEvent.KEYCODE_BUTTON_L1 -> "switch"
        KeyEvent.KEYCODE_BUTTON_START -> "pause"
        KeyEvent.KEYCODE_BUTTON_SELECT -> "back"
        else -> null
    }

    // --- Zero-Permission SAF Backup Export / Import ---

    @Suppress("DEPRECATION")
    private fun launchExportBackup(jsonPayload: String) {
        pendingExportJson = jsonPayload
        val stamp = SimpleDateFormat("yyyyMMdd", Locale.US).format(Date())
        val intent = Intent(Intent.ACTION_CREATE_DOCUMENT).apply {
            addCategory(Intent.CATEGORY_OPENABLE)
            type = "application/json"
            putExtra(Intent.EXTRA_TITLE, "slapshot-pines-backup-$stamp.json")
        }
        startActivityForResult(intent, REQ_EXPORT_BACKUP)
    }

    @Suppress("DEPRECATION")
    private fun launchImportBackup() {
        val intent = Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
            addCategory(Intent.CATEGORY_OPENABLE)
            type = "*/*"
            putExtra(Intent.EXTRA_MIME_TYPES, arrayOf("application/json", "text/plain"))
        }
        startActivityForResult(intent, REQ_IMPORT_BACKUP)
    }

    @Deprecated("Deprecated in Java")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (resultCode != RESULT_OK || data?.data == null) {
            if (requestCode == REQ_EXPORT_BACKUP) pendingExportJson = null
            return
        }
        val uri: Uri = data.data ?: return
        when (requestCode) {
            REQ_EXPORT_BACKUP -> {
                val payload = pendingExportJson
                pendingExportJson = null
                if (payload != null) {
                    val ok = runCatching {
                        requireNotNull(contentResolver.openOutputStream(uri, "wt")).use { out ->
                            out.write(payload.toByteArray(Charsets.UTF_8))
                            out.flush()
                        }
                        true
                    }.getOrDefault(false)
                    notifyJsBackupResult("export", ok, if (ok) "Backup exported safely." else "Could not write backup file.")
                }
            }
            REQ_IMPORT_BACKUP -> {
                val readResult = runCatching {
                    contentResolver.openInputStream(uri)?.use { input ->
                        val reader = BufferedReader(InputStreamReader(input, Charsets.UTF_8))
                        val chunk = CharArray(8192)
                        buildString {
                            while (true) {
                                val n = reader.read(chunk)
                                if (n < 0) break
                                require(length + n <= 4 * 1024 * 1024)
                                append(chunk, 0, n)
                            }
                        }
                    }
                }.getOrNull()
                if (readResult != null && readResult.isNotBlank()) {
                    val quoted = JSONObject.quote(readResult)
                    rink?.evaluateJavascript(
                        "if(window.SlapshotBackup){window.SlapshotBackup.onNativeImport($quoted);}",
                        null
                    )
                } else {
                    notifyJsBackupResult("import", false, "Backup file was empty, too large or unreadable.")
                }
            }
        }
    }

    private fun notifyJsBackupResult(kind: String, ok: Boolean, message: String) {
        val qMsg = JSONObject.quote(message)
        rink?.evaluateJavascript(
            "if(window.SlapshotBackup){window.SlapshotBackup.onNativeStatus('$kind',$ok,$qMsg);}",
            null
        )
    }

    // --- Lifecycle & System Bars ---

    private fun registerBackHandler() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            val callback = OnBackInvokedCallback { dispatchBackToGame() }
            backCallback = callback
            onBackInvokedDispatcher.registerOnBackInvokedCallback(
                OnBackInvokedDispatcher.PRIORITY_DEFAULT,
                callback
            )
        }
    }

    private fun dispatchBackToGame() {
        rink?.evaluateJavascript(
            "if (typeof handleAndroidBack === 'function') { handleAndroidBack(); }",
            null
        )
    }

    @Deprecated("Deprecated in Java")
    @Suppress("DEPRECATION")
    @SuppressLint("GestureBackNavigation")
    override fun onBackPressed() {
        dispatchBackToGame()
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) {
            applyImmersiveMode()
        }
    }

    @Suppress("DEPRECATION")
    private fun applyImmersiveMode() {
        if (Build.VERSION.SDK_INT >= 30) {
            window.setDecorFitsSystemWindows(false)
            window.insetsController?.apply {
                hide(WindowInsets.Type.systemBars())
                systemBarsBehavior = WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
            }
        } else {
            window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY or
                View.SYSTEM_UI_FLAG_LAYOUT_STABLE or View.SYSTEM_UI_FLAG_FULLSCREEN or
                View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION or
                View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
        }
    }

    override fun onPause() {
        rink?.let { webView ->
            webView.evaluateJavascript(
                "if (typeof handleAppPause === 'function') { handleAppPause(); } if (window.PocketPuckAudio) { window.PocketPuckAudio.backgroundMode(true); }",
                null
            )
            webView.onPause()
        }
        super.onPause()
    }

    override fun onResume() {
        super.onResume()
        applyImmersiveMode()
        rink?.let { webView ->
            webView.onResume()
            webView.evaluateJavascript(
                "if (window.PocketPuckAudio) { window.PocketPuckAudio.backgroundMode(false); }",
                null
            )
        }
    }

    override fun onDestroy() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            backCallback?.let { onBackInvokedDispatcher.unregisterOnBackInvokedCallback(it) }
            backCallback = null
        }
        rink?.let { webView ->
            (webView.parent as? ViewGroup)?.removeView(webView)
            webView.removeJavascriptInterface("PocketPuckHaptics")
            webView.removeJavascriptInterface("PocketPuckHost")
            webView.removeJavascriptInterface("PocketPuckStorage")
            webView.stopLoading()
            webView.destroy()
        }
        rink = null
        haptics = null
        host = null
        storage = null
        super.onDestroy()
    }

    // --- JavaScript Bridges ---

    private class HostBridge(private val activity: Activity) {
        @JavascriptInterface
        fun exitApp() {
            activity.runOnUiThread { activity.finishAndRemoveTask() }
        }

        @JavascriptInterface
        fun getDeviceProfile(): String {
            val am = activity.applicationContext.getSystemService(Context.ACTIVITY_SERVICE) as? ActivityManager
            val mi = ActivityManager.MemoryInfo()
            am?.getMemoryInfo(mi)
            val ramMb = (mi.totalMem / (1024L * 1024L)).toInt()
            val lowRam = am?.isLowRamDevice ?: false
            val cores = Runtime.getRuntime().availableProcessors()
            return JSONObject().apply {
                put("ramMb", ramMb)
                put("lowRam", lowRam)
                put("cores", cores)
                put("sdk", Build.VERSION.SDK_INT)
            }.toString()
        }
    }

    private class StorageBridge(private val activity: MainActivity) {
        private val prefs = activity.applicationContext.getSharedPreferences(SAVE_PREFS, Context.MODE_PRIVATE)

        @JavascriptInterface
        fun getItem(key: String): String? = prefs.getString(key, null)

        @JavascriptInterface
        fun setItem(key: String, value: String) {
            prefs.edit().putString(key, value).apply()
        }

        @JavascriptInterface
        fun removeItem(key: String) {
            prefs.edit().remove(key).apply()
        }

        @JavascriptInterface
        fun getAllJson(): String {
            val obj = JSONObject()
            for ((k, v) in prefs.all) {
                if (v is String) obj.put(k, v)
            }
            return obj.toString()
        }

        @JavascriptInterface
        fun exportBackup(jsonPayload: String) {
            activity.runOnUiThread { activity.launchExportBackup(jsonPayload) }
        }

        @JavascriptInterface
        fun importBackup() {
            activity.runOnUiThread { activity.launchImportBackup() }
        }
    }

    private class HapticBridge(context: Context) {
        private val vibrator: Vibrator? = run {
            val appCtx = context.applicationContext
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                val manager = appCtx.getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as? VibratorManager
                manager?.defaultVibrator
            } else {
                @Suppress("DEPRECATION")
                appCtx.getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator
            }
        }

        @JavascriptInterface
        fun vibrate(durationMs: Int, amplitude: Int) {
            val v = vibrator ?: return
            if (!v.hasVibrator()) return
            val clampedMs = durationMs.toLong().coerceIn(8L, 180L)
            val clampedAmp = amplitude.coerceIn(1, 255)
            try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    v.vibrate(VibrationEffect.createOneShot(clampedMs, clampedAmp))
                } else {
                    @Suppress("DEPRECATION")
                    v.vibrate(clampedMs)
                }
            } catch (_: SecurityException) {
            } catch (_: IllegalArgumentException) {
            }
        }
    }
}
