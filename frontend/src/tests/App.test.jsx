import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import App from '../App'

vi.mock('../api', () => ({
  sendMessage: vi.fn(),
  submitComplete: vi.fn().mockResolvedValue({ status: 'report_sent' }),
}))

describe('App state machine', () => {
  it('shows WelcomeScreen initially', () => {
    render(<App />)
    expect(screen.getByText(/Get Started/i)).toBeInTheDocument()
  })

  it('transitions to chat on Get Started click', async () => {
    const { sendMessage } = await import('../api')
    sendMessage.mockImplementation(async (_sid, _hist, _msg, onChunk, onDone) => {
      onChunk('What industry are you in?')
      onDone(false)
    })

    render(<App />)
    fireEvent.click(screen.getByText(/Get Started/i))
    expect(await screen.findByPlaceholderText(/Type your answer/i)).toBeInTheDocument()
  })
})
