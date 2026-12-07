# 00 Common setup (read once, applies to every question)

## New project (30 seconds)
1. New Project > **Empty Views Activity** (NOT "Empty Activity" = Compose).
2. Name: anything. Package: whatever is generated. Language: Kotlin (or Java, see note). Min SDK: default. Finish.
3. Wait for the Gradle bar at the bottom to finish BEFORE editing/running.

## Where things are (Android view, left panel)
- `app > res > layout > activity_main.xml`  = UI (like HTML). Use the **Code** button top-right, paste XML.
- `app > kotlin+java > <package> > MainActivity.kt`  = logic (like the main class).
- `app > manifests > AndroidManifest.xml`  = registry of screens/permissions.

## Rules that stop 90% of problems
- Keep the **first line** of each Kotlin file (`package ...`) as the IDE generated it.
- Keep `android:id="@+id/main"` on the root layout. The template code looks it up; missing = crash.
- NEVER accept `import android.R`. If `R` is red, wait for Gradle sync / Build > Rebuild Project.
- Each new screen = new Activity class + new layout XML + `<activity>` in manifest.
  Easiest: right-click package > New > Activity > Empty Views Activity (does all three).
- Id in XML `@+id/btnLogin`  <->  code `R.id.btnLogin`.
- Red errors block build. Yellow warnings (hard-coded string etc.) do NOT. Ignore them.

## Run on the phone
Select phone in the device dropdown at top > green Run triangle.

### Xiaomi: INSTALL_FAILED_USER_RESTRICTED  (your error)
Settings > Additional settings > Developer options:
- Turn ON **USB debugging**
- Turn ON **Install via USB**   (needs Mi account login + SIM/data, once)
- Turn ON **USB debugging (Security settings)** if present
- Turn OFF **MIUI/HyperOS optimization** if present, then reboot phone.
Replug the cable, accept the prompt, Run again.
If it still refuses, tap "Install" on the phone's popup quickly (it times out).

## Standard template block (already in generated MainActivity, keep it)
```kotlin
enableEdgeToEdge()
setContentView(R.layout.activity_main)
ViewCompat.setOnApplyWindowInsetsListener(findViewById(R.id.main)) { v, insets ->
    val systemBars = insets.getInsets(WindowInsetsCompat.Type.systemBars())
    v.setPadding(systemBars.left, systemBars.top, systemBars.right, systemBars.bottom)
    insets
}
```
Your own code goes AFTER this block, still inside `onCreate`.

## Kotlin vs Java cheat
| Java | Kotlin |
|---|---|
| `TextView t = findViewById(R.id.t);` | `val t = findViewById<TextView>(R.id.t)` |
| `t.setText("x")` | `t.text = "x"` |
| `et.getText().toString()` | `et.text.toString()` |
| `b.setOnClickListener(v -> {...})` | `b.setOnClickListener { ... }` |
| `new Intent(this, B.class)` | `Intent(this, B::class.java)` |
| `intent.getStringExtra("k")` | `intent.getStringExtra("k")` |
