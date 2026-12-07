# multiple_activities: two screens, pass data with Intent

Goal: MainActivity takes name + age, sends to SecondActivity which displays it. (Syllabus lab 3.)

## Steps
1. New project (see 00_common_setup.md). Replace MainActivity files below.
2. **Create second screen:** right-click the package folder > New > Activity > **Empty Views Activity**, name `SecondActivity`. This creates `SecondActivity.kt`, `activity_second.xml` AND the manifest entry.
3. Replace both second-screen files below.
4. Run.

## Manifest check (only if you made the files by hand)
Inside `<application>` in AndroidManifest.xml:
```xml
<activity android:name=".SecondActivity" android:exported="false" />
```
Forgetting this = app crashes on button press.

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

    <EditText
        android:id="@+id/etName"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:hint="Name"
        android:inputType="textPersonName" />

    <EditText
        android:id="@+id/etAge"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:hint="Age"
        android:inputType="number" />

    <Button
        android:id="@+id/btnSend"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="16dp"
        android:text="Go to second screen" />
</LinearLayout>
```

## MainActivity.kt
```kotlin
package com.example.multi   // keep YOUR generated package line

import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.EditText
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

        val etName = findViewById<EditText>(R.id.etName)
        val etAge = findViewById<EditText>(R.id.etAge)
        val btnSend = findViewById<Button>(R.id.btnSend)

        btnSend.setOnClickListener {
            val name = etName.text.toString().trim()
            val age = etAge.text.toString().toIntOrNull() ?: 0
            if (name.isEmpty()) {
                Toast.makeText(this, "Enter a name", Toast.LENGTH_SHORT).show()
                return@setOnClickListener
            }
            val intent = Intent(this, SecondActivity::class.java)
            intent.putExtra("NAME", name)
            intent.putExtra("AGE", age)
            startActivity(intent)
        }
    }
}
```

## activity_second.xml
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
        android:id="@+id/tvResult"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:textSize="22sp" />

    <Button
        android:id="@+id/btnBack"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_marginTop="16dp"
        android:text="Back" />
</LinearLayout>
```

## SecondActivity.kt
```kotlin
package com.example.multi   // keep YOUR package line

import android.os.Bundle
import android.widget.Button
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity

class SecondActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_second)

        val name = intent.getStringExtra("NAME") ?: "Unknown"
        val age = intent.getIntExtra("AGE", 0)

        findViewById<TextView>(R.id.tvResult).text = "Name: $name\nAge: $age"
        findViewById<Button>(R.id.btnBack).setOnClickListener { finish() }
    }
}
```
(Second screen skips the edge-to-edge block, so content may sit near the status bar. That is fine.)

## Likely extras

### Implicit intents (open web page / dialer / share)
```kotlin
import android.net.Uri
startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://developer.android.com")))
startActivity(Intent(Intent.ACTION_DIAL, Uri.parse("tel:1234567890")))
val share = Intent(Intent.ACTION_SEND).apply { type = "text/plain"; putExtra(Intent.EXTRA_TEXT, "Hi") }
startActivity(Intent.createChooser(share, "Share via"))
```

### Get a result back from SecondActivity
In MainActivity (class level):
```kotlin
import androidx.activity.result.contract.ActivityResultContracts
private val launcher = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { r ->
    if (r.resultCode == RESULT_OK) {
        Toast.makeText(this, "Got: " + r.data?.getStringExtra("REPLY"), Toast.LENGTH_SHORT).show()
    }
}
// launch instead of startActivity:  launcher.launch(intent)
```
In SecondActivity, before finishing:
```kotlin
setResult(RESULT_OK, Intent().putExtra("REPLY", "done"))   // import android.content.Intent
finish()
```

### Pass a whole object
Easiest: `@Parcelize data class User(val name: String, val age: Int) : Parcelable` (needs plugin `kotlin-parcelize`). Otherwise just send primitives like above.
