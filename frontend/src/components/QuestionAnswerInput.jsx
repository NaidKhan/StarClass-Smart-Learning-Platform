import { CheckOutlined, CloseOutlined } from '@ant-design/icons'
import { Input } from 'antd'

function ChoiceOption({ optionKey, text, selected, onClick, disabled, square = false }) {
  return (
    <button
      type="button"
      className={`answer-option ${selected ? 'selected' : ''} ${square ? 'square' : ''}`}
      onClick={onClick}
      disabled={disabled}
      aria-pressed={selected}
    >
      <span className="option-key">{optionKey}</span>
      <span className="option-text">{text}</span>
      <span className="option-indicator">
        {selected ? <CheckOutlined /> : null}
      </span>
    </button>
  )
}

export default function QuestionAnswerInput({ question, value, onChange, disabled = false }) {
  const options = question.options || []

  if (question.type === 'single_choice') {
    return (
      <div className="answer-options" role="radiogroup" aria-label="Answer options">
        {options.map((option) => (
          <ChoiceOption
            key={option.key}
            optionKey={option.key}
            text={option.text}
            selected={value === option.key}
            disabled={disabled}
            onClick={() => !disabled && onChange(option.key)}
          />
        ))}
      </div>
    )
  }

  if (question.type === 'multiple_choice') {
    const selectedValues = Array.isArray(value) ? value : []
    const toggle = (key) => {
      if (disabled) return
      const next = selectedValues.includes(key)
        ? selectedValues.filter((item) => item !== key)
        : [...selectedValues, key].sort()
      onChange(next)
    }
    return (
      <div className="answer-options" role="group" aria-label="Answer options">
        <div className="answer-hint">Select all that apply. Partial selections do not earn points.</div>
        {options.map((option) => (
          <ChoiceOption
            key={option.key}
            optionKey={option.key}
            text={option.text}
            selected={selectedValues.includes(option.key)}
            disabled={disabled}
            onClick={() => toggle(option.key)}
            square
          />
        ))}
      </div>
    )
  }

  if (question.type === 'true_false') {
    const normalized = typeof value === 'string' ? value.toLowerCase() : ''
    return (
      <div className="answer-options answer-options-inline" role="radiogroup" aria-label="True or false">
        {[
          { key: 'true', label: 'True', icon: <CheckOutlined /> },
          { key: 'false', label: 'False', icon: <CloseOutlined /> },
        ].map((item) => (
          <button
            key={item.key}
            type="button"
            className={`answer-option answer-option-bool ${normalized === item.key ? 'selected' : ''}`}
            onClick={() => !disabled && onChange(item.key)}
            disabled={disabled}
            aria-pressed={normalized === item.key}
          >
            <span className="option-indicator">{normalized === item.key ? item.icon : null}</span>
            <span className="option-text">{item.label}</span>
          </button>
        ))}
      </div>
    )
  }

  return (
    <div className="answer-short">
      <Input.TextArea
        value={typeof value === 'string' ? value : ''}
        onChange={(event) => !disabled && onChange(event.target.value)}
        placeholder="Write your answer clearly in your own words…"
        rows={5}
        maxLength={2000}
        showCount
        disabled={disabled}
      />
      <div className="answer-hint" style={{ marginTop: 8 }}>
        Short-answer responses are reviewed and graded by your instructor. You can earn partial credit.
      </div>
    </div>
  )
}
