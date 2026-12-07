# ui: widgets form (EditText, CheckBox, RadioGroup, Spinner, Toast, Dialog, Snackbar)

Goal: one registration form that uses every Module 2 widget. If the question asks for any subset, delete the rest.

## Steps
1. New project (see 00_common_setup.md).
2. Replace `activity_main.xml` and `MainActivity.kt` with the below.
3. Run. Fill form, press Submit: dialog shows summary, snackbar appears.

## activity_main.xml
```xml
<?xml version="1.0" encoding="utf-8"?>
<ScrollView xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/main"
    android:layout_width="match_parent"
    android:layout_height="match_parent">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="vertical"
        android:padding="20dp">

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="Registration"
            android:textSize="26sp"
            android:textStyle="bold" />

        <EditText
            android:id="@+id/etName"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:hint="Full name"
            android:inputType="textPersonName" />

        <EditText
            android:id="@+id/etEmail"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:hint="Email"
            android:inputType="textEmailAddress" />

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="12dp"
            android:text="Gender" />

        <RadioGroup
            android:id="@+id/rgGender"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:orientation="horizontal">

            <RadioButton
                android:id="@+id/rbMale"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:text="Male" />

            <RadioButton
                android:id="@+id/rbFemale"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:text="Female" />
        </RadioGroup>

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="12dp"
            android:text="Favourite language" />

        <Spinner
            android:id="@+id/spLang"
            android:layout_width="match_parent"
            android:layout_height="wrap_content" />

        <CheckBox
            android:id="@+id/cbAgree"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="12dp"
            android:text="I agree to the terms" />

        <Button
            android:id="@+id/btnSubmit"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="12dp"
            android:enabled="false"
            android:text="Submit" />
    </LinearLayout>
</ScrollView>
```
Root is a ScrollView with the `main` id (still fine for the insets block).

## MainActivity.kt
```kotlin
package com.example.ui   // keep YOUR generated package line

import android.os.Bundle
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.CheckBox
import android.widget.EditText
import android.widget.RadioButton
import android.widget.RadioGroup
import android.widget.Spinner
import android.widget.Toast
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import com.google.android.material.snackbar.Snackbar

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
        val etEmail = findViewById<EditText>(R.id.etEmail)
        val rgGender = findViewById<RadioGroup>(R.id.rgGender)
        val spLang = findViewById<Spinner>(R.id.spLang)
        val cbAgree = findViewById<CheckBox>(R.id.cbAgree)
        val btnSubmit = findViewById<Button>(R.id.btnSubmit)

        // Spinner data (android.R is written in full here, no import needed)
        val langs = listOf("Kotlin", "Java", "Python", "C++")
        spLang.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, langs)

        // Checkbox enables the button
        cbAgree.setOnCheckedChangeListener { _, isChecked -> btnSubmit.isEnabled = isChecked }

        btnSubmit.setOnClickListener {
            val name = etName.text.toString().trim()
            val email = etEmail.text.toString().trim()
            if (name.isEmpty()) { etName.error = "Required"; return@setOnClickListener }
            if (email.isEmpty()) { etEmail.error = "Required"; return@setOnClickListener }

            val checkedId = rgGender.checkedRadioButtonId
            val gender = if (checkedId == -1) "Not selected"
                         else findViewById<RadioButton>(checkedId).text.toString()
            val lang = spLang.selectedItem.toString()

            val summary = "Name: $name\nEmail: $email\nGender: $gender\nLanguage: $lang"

            Toast.makeText(this, "Submitted", Toast.LENGTH_SHORT).show()

            AlertDialog.Builder(this)
                .setTitle("Summary")
                .setMessage(summary)
                .setPositiveButton("OK") { _, _ ->
                    Snackbar.make(findViewById(R.id.main), "Saved", Snackbar.LENGTH_LONG)
                        .setAction("Undo") { Toast.makeText(this, "Undone", Toast.LENGTH_SHORT).show() }
                        .show()
                }
                .setNegativeButton("Cancel", null)
                .show()
        }
    }
}
```

## Quick reference for variations
- Toast: `Toast.makeText(this, "msg", Toast.LENGTH_SHORT).show()`
- Spinner selection listener:
```kotlin
import android.view.View
import android.widget.AdapterView
spLang.onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
    override fun onItemSelected(p: AdapterView<*>?, v: View?, pos: Int, id: Long) {
        Toast.makeText(this@MainActivity, langs[pos], Toast.LENGTH_SHORT).show()
    }
    override fun onNothingSelected(p: AdapterView<*>?) {}
}
```
- RadioGroup listener: `rgGender.setOnCheckedChangeListener { _, id -> ... findViewById<RadioButton>(id).text }`
- ImageView: `<ImageView android:layout_width="100dp" android:layout_height="100dp" android:src="@mipmap/ic_launcher" android:scaleType="centerCrop" />` (drag your own image into `res/drawable` and use `@drawable/name`, lowercase names only).
- Visibility: `view.visibility = View.GONE / INVISIBLE / VISIBLE`.
- gravity = content inside the view; layout_gravity = the view inside its parent.
- layout_weight: set `layout_width="0dp"` (horizontal) plus `layout_weight="1"`.
- Options menu: create `res/menu/main_menu.xml` (right-click res > New > Android Resource File > type Menu), then in the activity override `onCreateOptionsMenu` (inflate with `menuInflater.inflate(R.menu.main_menu, menu); return true`) and `onOptionsItemSelected`.
