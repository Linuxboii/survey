export default function CompletionScreen() {
  return (
    <div className="completion-screen">
      <div className="completion-ring">
        <span className="completion-check">✓</span>
      </div>

      <h1 className="completion-title">All done.</h1>

      <p className="completion-body">
        We're reviewing your business profile and building your automation report.
        Expect it in your inbox shortly.
      </p>
    </div>
  )
}
