# login_ui: Login screen with layouts and widgets

Goal: username + password + button, validate, show Toast / welcome text. (Syllabus lab 2.)

## Steps
1. New project (see 00_common_setup.md).
2. Replace `activity_main.xml` and `MainActivity.kt` with the below.
3. Run. Login with `admin` / `1234`.

## activity_main.xml
```xml
<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/main"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:gravity="center"
    android:padding="24dp">

    <TextView
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="Login"
        android:textSize="28sp"
        android:textStyle="bold" />

    <EditText
        android:id="@+id/etUsername"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="24dp"
        android:hint="Username"
        android:inputType="textPersonName" />

    <EditText
        android:id="@+id/etPassword"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:hint="Password"
        android:inputType="textPassword" />

    <Button
        android:id="@+id/btnLogin"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="16dp"
        android:text="Login" />

    <TextView
        android:id="@+id/tvResult"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_marginTop="16dp"
        android:textSize="18sp" />
</LinearLayout>
```

## MainActivity.kt
```kotlin
package com.example.login   // keep YOUR generated package line

import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import android.widget.TextView
import android.widget.Toast
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContentView(R.layout.activity_main)
        ViewCompat.setOnApplyWindowInsetsListener(findViewById(R.id.main)) { v, insets ->
            val s = insets.getInsets(WindowInsetsCompat.Type.systemBars())
            v.setPadding(s.left, s.top, s.right, s.bottom)
            insets
        }

        val etUsername = findViewById<EditText>(R.id.etUsername)
        val etPassword = findViewById<EditText>(R.id.etPassword)
        val btnLogin = findViewById<Button>(R.id.btnLogin)
        val tvResult = findViewById<TextView>(R.id.tvResult)

        btnLogin.setOnClickListener {
            val user = etUsername.text.toString().trim()
            val pass = etPassword.text.toString()

            if (user.isEmpty()) { etUsername.error = "Required"; return@setOnClickListener }
            if (pass.isEmpty()) { etPassword.error = "Required"; return@setOnClickListener }

            if (user == "admin" && pass == "1234") {
                tvResult.text = "Welcome, $user"
                Toast.makeText(this, "Login successful", Toast.LENGTH_SHORT).show()
            } else {
                tvResult.text = ""
                Toast.makeText(this, "Invalid credentials", Toast.LENGTH_SHORT).show()
            }
        }
    }
}
```

## Things the examiner may ask to vary
- "Use RelativeLayout / ConstraintLayout": swap the root tag. ConstraintLayout children need constraints, e.g. `app:layout_constraintTop_toTopOf="parent"`, `app:layout_constraintStart_toStartOf="parent"`, `app:layout_constraintEnd_toEndOf="parent"` (add `xmlns:app="http://schemas.android.com/apk/res-auto"` on root). Easier: stay with LinearLayout unless forced.
- RelativeLayout: `android:layout_below="@id/etUsername"`, `android:layout_centerHorizontal="true"`.
- Side-by-side buttons: nested horizontal LinearLayout, each button `layout_width="0dp"` + `layout_weight="1"`.
- Show/hide password checkbox: `etPassword.inputType = if (isChecked) InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_VISIBLE_PASSWORD else InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD` (import android.text.InputType).
- Remember checkbox: see SharedPreferences guide if provided.
