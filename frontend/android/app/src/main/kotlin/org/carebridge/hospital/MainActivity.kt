package org.carebridge.hospital

import android.app.Activity
import android.content.Intent
import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import org.json.JSONObject
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

class MainActivity : FlutterActivity() {
    private val prefs by lazy { getSharedPreferences("carebridge", Context.MODE_PRIVATE) }
    private val alias = "carebridge-session-v1"

    private fun key(): SecretKey {
        val ks = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (ks.getKey(alias, null) as? SecretKey)?.let { return it }
        val generator = KeyGenerator.getInstance("AES", "AndroidKeyStore")
        generator.init(KeyGenParameterSpec.Builder(alias, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
            .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build())
        return generator.generateKey()
    }

    private fun cookies(origin: String): JSONObject {
        prefs.getString("endpoint", null)?.let { selected ->
            val uri = java.net.URI(selected)
            val expected = java.net.URI(origin)
            fun port(value: java.net.URI) =
                if (value.port >= 0) value.port else if (value.scheme == "https") 443 else 80
            check(uri.scheme == expected.scheme && uri.host.equals(expected.host, ignoreCase = true)
                    && port(uri) == port(expected))
        }
        val data = prefs.getString("jar", null) ?: return JSONObject()
        if (prefs.getString("origin", null) != origin) return JSONObject()
        val parts = data.split(".")
        val cipher = Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.DECRYPT_MODE, key(), GCMParameterSpec(128, Base64.decode(parts[0], Base64.NO_WRAP)))
        cipher.updateAAD(origin.toByteArray())
        return JSONObject(String(cipher.doFinal(Base64.decode(parts[1], Base64.NO_WRAP)), Charsets.UTF_8))
    }

    private var pendingFile: Pair<ByteArray, MethodChannel.Result>? = null

    @Deprecated("Android activity result callback")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        if (requestCode != 7101) {
            super.onActivityResult(requestCode, resultCode, data)
            return
        }
        val pending = pendingFile ?: return
        pendingFile = null
        val uri = data?.data
        if (resultCode != Activity.RESULT_OK || uri == null) {
            pending.second.success(false)
            return
        }
        val resolver = applicationContext.contentResolver
        Thread {
            try {
                val output = resolver.openOutputStream(uri, "wt") ?: error("Unavailable document")
                output.use { it.write(pending.first) }
                runOnUiThread { pending.second.success(true) }
            } catch (_: Exception) {
                runOnUiThread { pending.second.error("document", "The selected file could not be saved.", null) }
            }
        }.start()
    }

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "org.carebridge.hospital/documents")
            .setMethodCallHandler { call, result ->
                if (call.method != "save") {
                    result.notImplemented()
                    return@setMethodCallHandler
                }
                val bytes = call.argument<ByteArray>("bytes")
                val name = call.argument<String>("name")
                val type = call.argument<String>("type")
                if (pendingFile != null || bytes == null || bytes.isEmpty() || name == null ||
                    !name.matches(Regex("[A-Za-z0-9_.-]{1,120}")) || type !in setOf("application/pdf", "text/csv")) {
                    result.error("document", "Unable to start this download.", null)
                    return@setMethodCallHandler
                }
                try {
                    pendingFile = bytes to result
                    startActivityForResult(Intent(Intent.ACTION_CREATE_DOCUMENT).apply {
                        addCategory(Intent.CATEGORY_OPENABLE)
                        setType(type)
                        putExtra(Intent.EXTRA_TITLE, name)
                    }, 7101)
                } catch (_: Exception) {
                    pendingFile = null
                    result.error("document", "No document destination is available.", null)
                }
            }
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "org.carebridge.hospital/session")
            .setMethodCallHandler { call, result ->
                try {
                    when (call.method) {
                        "endpoint" -> result.success(prefs.getString("endpoint", null))
                        "setEndpoint" -> {
                            val url = call.arguments as String
                            val editor = prefs.edit()
                            if (url != prefs.getString("endpoint", null)) editor.remove("jar").remove("origin")
                            check(editor.putString("endpoint", url).commit())
                            result.success(null)
                        }
                        "cookies" -> {
                            val jar = cookies(call.arguments as String)
                            result.success(jar.keys().asSequence().map { name -> name to jar.getJSONObject(name) }
                                .filter { (_, c) -> c.getLong("until") == 0L || c.getLong("until") > System.currentTimeMillis() }
                                .joinToString("; ") { (name, c) -> name + "=" + c.getString("value") })
                        }
                        "store" -> {
                            val origin = call.argument<String>("origin")!!
                            val name = call.argument<String>("name")!!
                            require(name in setOf("sessionid", "csrftoken"))
                            val value = call.argument<String>("value")!!
                            val until = call.argument<Number>("until")!!.toLong()
                            val jar = cookies(origin)
                            if (value.isEmpty() || until != 0L && until <= System.currentTimeMillis()) jar.remove(name)
                            else jar.put(name, JSONObject().put("value", value).put("until", until))
                            val cipher = Cipher.getInstance("AES/GCM/NoPadding")
                            cipher.init(Cipher.ENCRYPT_MODE, key())
                            cipher.updateAAD(origin.toByteArray())
                            val encrypted = cipher.doFinal(jar.toString().toByteArray())
                            val data = Base64.encodeToString(cipher.iv, Base64.NO_WRAP) + "." + Base64.encodeToString(encrypted, Base64.NO_WRAP)
                            check(prefs.edit().putString("origin", origin).putString("jar", data).commit())
                            result.success(null)
                        }
                        else -> result.notImplemented()
                    }
                } catch (e: Exception) {
                    result.error("storage", "Secure session storage unavailable.", null)
                }
            }
    }
}
