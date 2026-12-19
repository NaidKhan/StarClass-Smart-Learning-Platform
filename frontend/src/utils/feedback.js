// Feedback bridge: lets non-component helpers (like API error handlers) call Ant Design's
// context-aware message API without falling back to static methods.
let api = null

export function bindFeedback(feedbackApi) {
  api = feedbackApi
}

export const toast = {
  success: (content, duration = 3) => api?.message?.success(content, duration),
  error: (content, duration = 4.5) => api?.message?.error(content, duration),
  info: (content, duration = 3) => api?.message?.info(content, duration),
  warning: (content, duration = 3.5) => api?.message?.warning(content, duration),
  loading: (content = 'Loading...') => api?.message?.loading(content, 0),
  dismiss: () => api?.message?.destroy(),
}

export function getModal() {
  return api?.modal
}
