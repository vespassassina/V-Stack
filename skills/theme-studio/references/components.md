# Component snippets

Plain HTML uses the `base.css` classes. Tailwind uses theme role names.
SwiftUI uses `Theme`. Every snippet keeps all states.

## Button

```html
<button class="btn btn-primary">Save changes</button>
<button class="btn btn-secondary">Cancel</button>
```

```html
<button class="inline-flex h-9 items-center gap-2 rounded-md bg-accent px-3 text-sm font-medium text-accent-fg
  hover:bg-accent-hover focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus
  disabled:opacity-50">Save changes</button>
```

```swift
struct PrimaryButtonStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(Theme.Fonts.sm.weight(.medium))
            .foregroundStyle(Theme.Colors.accentFg)
            .frame(height: Theme.Metrics.controlHeight)
            .padding(.horizontal, Theme.Metrics.controlPaddingX)
            .background(configuration.isPressed ? Theme.Colors.accentHover : Theme.Colors.accent,
                        in: RoundedRectangle(cornerRadius: Theme.Radius.md))
    }
}
```

## Text field with label, hint and error

```html
<div class="field">
  <label class="label" for="email">Email</label>
  <input class="input" id="email" aria-invalid="true" aria-describedby="email-hint">
  <span class="hint" id="email-hint" style="color:var(--danger-text)">Enter a full address.</span>
</div>
```

```swift
VStack(alignment: .leading, spacing: Theme.Space.s1) {
    Text("Email").font(Theme.Fonts.sm.weight(.medium)).foregroundStyle(Theme.Colors.text)
    TextField("name@example.com", text: $email)
        .font(Theme.Fonts.base)
        .padding(.horizontal, Theme.Metrics.controlPaddingX)
        .frame(height: Theme.Metrics.controlHeight)
        .background(Theme.Colors.surface, in: RoundedRectangle(cornerRadius: Theme.Radius.md))
        .overlay(RoundedRectangle(cornerRadius: Theme.Radius.md)
            .stroke(error == nil ? Theme.Colors.border : Theme.Colors.danger, lineWidth: Theme.Metrics.border))
    if let error { Text(error).font(Theme.Fonts.xs).foregroundStyle(Theme.Colors.dangerText) }
}
```

## Card

```html
<article class="card"><h4>Title</h4><p style="color:var(--text-muted)">One line of context.</p></article>
```

```swift
VStack(alignment: .leading, spacing: Theme.Space.s2) { content }
    .padding(Theme.Space.s5)
    .background(Theme.Colors.surface, in: RoundedRectangle(cornerRadius: Theme.Radius.lg))
    .overlay(RoundedRectangle(cornerRadius: Theme.Radius.lg).stroke(Theme.Colors.borderSubtle))
```

## List row (settings, iOS style)

```swift
HStack {
    Text(title).font(Theme.Fonts.base).foregroundStyle(Theme.Colors.text)
    Spacer()
    Text(value).font(Theme.Fonts.sm).foregroundStyle(Theme.Colors.textMuted)
    Image(systemName: "chevron.right").font(Theme.Fonts.xs).foregroundStyle(Theme.Colors.textSubtle)
}
.padding(.vertical, Theme.Space.s3).padding(.horizontal, Theme.Space.s4)
```

## Table

```html
<table class="table">
  <thead><tr><th>Project</th><th>Status</th><th class="num">Amount</th></tr></thead>
  <tbody><tr><td>Billing</td><td><span class="badge badge-success">Live</span></td><td class="num">12,480.00</td></tr></tbody>
</table>
```

## Empty state

```html
<div class="card" style="display:grid;gap:var(--space-3);justify-items:center;text-align:center;border-style:dashed">
  <h4>No reports yet</h4>
  <p style="color:var(--text-muted)">Reports appear here after your first sync.</p>
  <button class="btn btn-secondary">Run a sync</button>
</div>
```

## Dialog

```html
<dialog class="card card-raised" style="max-width:440px;padding:var(--space-6)">
  <h3>Delete project?</h3>
  <p style="color:var(--text-muted);margin-top:var(--space-2)">This removes 14 reports. It cannot be undone.</p>
  <div style="display:flex;gap:var(--space-2);justify-content:flex-end;margin-top:var(--space-6)">
    <button class="btn btn-ghost">Cancel</button><button class="btn btn-danger">Delete project</button>
  </div>
</dialog>
```

## Status

```html
<span class="badge badge-warning">Due soon</span>
<div class="alert alert-danger" role="alert">Export failed. Check the file and try again.</div>
```
