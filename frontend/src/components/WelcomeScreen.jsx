import { useState } from 'react'

export default function WelcomeScreen({ onStart }) {
  const [name, setName]   = useState('')
  const [phone, setPhone] = useState('')
  const canBegin = name.trim() && phone.trim()

  return (
    <div className="welcome-screen">
      <img src="./avlokai-logo.jpeg" alt="Avlokai" className="brand-logo" />
      <p className="welcome-eyebrow">Avlokai · Automation Discovery</p>

      <h1 className="welcome-headline">
        What's eating your<br />team's time?
      </h1>

      <p className="welcome-sub">
        Ten quick questions. We'll map your biggest automation opportunities and send you a tailored report.
      </p>

      <div className="welcome-pills">
        <span className="welcome-pill">10 questions</span>
        <span className="welcome-pill">~4 minutes</span>
        <span className="welcome-pill">Free analysis</span>
      </div>

      <div className="welcome-fields">
        <input
          className="welcome-input"
          type="text"
          placeholder="Your name"
          value={name}
          onChange={e => setName(e.target.value)}
          autoComplete="name"
        />
        <input
          className="welcome-input"
          type="tel"
          placeholder="Phone number"
          value={phone}
          onChange={e => setPhone(e.target.value)}
          autoComplete="tel"
        />
      </div>

      <button
        className="welcome-btn"
        onClick={() => onStart(name.trim(), phone.trim())}
        disabled={!canBegin}
      >
        Begin
      </button>
    </div>
  )
}
