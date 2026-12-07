# hello_world: Hello World app

Goal: show text, a button changes it. (Syllabus lab 1.)

## Steps
1. New project (see 00_common_setup.md).
2. Replace `activity_main.xml` (Code view) with the XML below.
3. Replace `MainActivity.kt` with the code below.
4. Run.

## activity_main.xml
```xml
<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/main"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:gravity="center"
    android:padding="16dp">

    <TextView
        android:id="@+id/tvMessage"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="Hello World!"
        android:textSize="24sp" />

    <Button
        android:id="@+id/btnClick"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_marginTop="16dp"
        android:text="Click me" />
</LinearLayout>
```

## MainActivity.kt
```kotlin
package com.example.hello   // keep YOUR generated package line

import android.os.Bundle
import android.widget.Button
import android.widget.TextView
import android.widget.Toast
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat

class MainActivity : AppCompatActivity() {
    private var count = 0

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContentView(R.layout.activity_main)
        ViewCompat.setOnApplyWindowInsetsListener(findViewById(R.id.main)) { v, insets ->
            val s = insets.getInsets(WindowInsetsCompat.Type.systemBars())
            v.setPadding(s.left, s.top, s.right, s.bottom)
            insets
        }

        val tvMessage = findViewById<TextView>(R.id.tvMessage)
        val btnClick = findViewById<Button>(R.id.btnClick)

        btnClick.setOnClickListener {
            count++
            tvMessage.text = "Clicked $count times"
            Toast.makeText(this, "Button works!", Toast.LENGTH_SHORT).show()
        }
    }
}
```

## If asked just "Hello World" with no button
Only edit the `android:text` of the TextView in the XML. The template already shows a "Hello World!" TextView, but it has no id, so add one if code needs it.

## Lifecycle bonus (commonly asked)
Add inside the class, log in LogCat (filter "LIFE"):
```kotlin
override fun onStart() { super.onStart(); android.util.Log.d("LIFE", "onStart") }
override fun onResume() { super.onResume(); android.util.Log.d("LIFE", "onResume") }
override fun onPause() { super.onPause(); android.util.Log.d("LIFE", "onPause") }
override fun onStop() { super.onStop(); android.util.Log.d("LIFE", "onStop") }
override fun onDestroy() { super.onDestroy(); android.util.Log.d("LIFE", "onDestroy") }
```
Order: launch = onCreate, onStart, onResume. Home = onPause, onStop. Rotate = destroy and recreate.
