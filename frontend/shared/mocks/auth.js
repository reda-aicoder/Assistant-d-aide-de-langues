function wait(milliseconds) {
  return new Promise((resolve) => setTimeout(resolve, milliseconds))
}

function createMockUser({ email, name, role }) {
  return {
    id: 'demo-user-id',
    name: name || email.split('@')[0],
    email,
    role: role || 'student',
  }
}

const scenarios = {
  'restaurant-fr': { title: 'Au restaurant', language: 'fr' },
  'travel-fr': { title: 'En voyage', language: 'fr' },
  'hospital-fr': { title: 'À l’hôpital', language: 'fr' },
  'job-fr': { title: 'Entretien d’embauche', language: 'fr' },
  'restaurant-en': { title: 'At the restaurant', language: 'en' },
  'travel-en': { title: 'On a trip', language: 'en' },
  'hospital-en': { title: 'At the hospital', language: 'en' },
  'job-en': { title: 'Job interview', language: 'en' },
}

let demoClass = null
let nextSessionNumber = 1
const demoStudents = []
const sessions = new Map()

export async function mockAuthRequest({ path, method, body }) {
  await wait(400)

  if (method === 'POST' && path === '/auth/login') {
    return {
      access_token: 'demo-token',
      token_type: 'bearer',
      user: createMockUser(body),
    }
  }

  if (method === 'POST' && path === '/auth/register') {
    return {
      access_token: 'demo-token',
      token_type: 'bearer',
      user: createMockUser(body),
    }
  }

  if (method === 'GET' && path === '/auth/me') {
    return createMockUser({
      email: 'eleve@example.com',
      name: 'Élève démo',
      role: 'student',
    })
  }

  if (method === 'GET' && path === '/classes') {
    return demoClass ? [demoClass] : []
  }

  if (method === 'POST' && path === '/classes') {
    demoClass = {
      id: 'demo-class-id',
      name: body.name,
      join_code: 'FR25AB',
    }
    demoStudents.length = 0

    return {
      id: demoClass.id,
      join_code: demoClass.join_code,
    }
  }

  if (method === 'POST' && path === '/classes/join') {
    if (!demoClass || body.join_code !== demoClass.join_code) {
      const error = new Error('Class code not found')
      error.code = 'NOT_FOUND'
      throw error
    }

    if (!demoStudents.some((student) => student.id === 'demo-student')) {
      demoStudents.push({
        id: 'demo-student',
        name: 'Demo student',
      })
    }

    return null
  }

  const studentsMatch = path.match(/^\/classes\/([^/]+)\/students$/)
  if (method === 'GET' && studentsMatch) {
    return demoStudents
  }

  if (method === 'POST' && path === '/sessions') {
    const sessionId = `demo-session-${nextSessionNumber++}`
    const scenario = scenarios[body.scenario_id] || {
      title: 'Guided conversation',
      language: 'en',
    }
    const inEnglish = scenario.language === 'en'

    sessions.set(sessionId, {
      scenario,
      level: body.level,
      turnCount: 1,
      ended: false,
    })

    return {
      session_id: sessionId,
      opening_message: inEnglish
        ? 'Hello! What would you like to talk about today?'
        : 'Bonjour ! De quoi aimerais-tu parler aujourd’hui ?',
      scenario: {
        id: body.scenario_id,
        title: scenario.title,
        language: scenario.language,
      },
    }
  }

  const messageMatch = path.match(/^\/sessions\/([^/]+)\/messages$/)
  if (method === 'POST' && messageMatch) {
    const session = sessions.get(messageMatch[1])

    if (!session) {
      const error = new Error('Session not found')
      error.code = 'NOT_FOUND'
      throw error
    }

    if (session.ended) {
      const error = new Error('Session has ended')
      error.code = 'SESSION_ENDED'
      throw error
    }

    session.turnCount += 1

    return {
      reply:
        session.scenario.language === 'en'
          ? 'Great! Can you tell me a little more?'
          : 'Très bien ! Peux-tu m’en dire un peu plus ?',
      turn_index: session.turnCount,
      flagged: false,
    }
  }

  const endMatch = path.match(/^\/sessions\/([^/]+)\/end$/)
  if (method === 'POST' && endMatch) {
    const session = sessions.get(endMatch[1])

    if (!session) {
      const error = new Error('Session not found')
      error.code = 'NOT_FOUND'
      throw error
    }

    session.ended = true
    const inEnglish = session.scenario.language === 'en'

    return {
      session_id: endMatch[1],
      summary: inEnglish
        ? 'You practiced a short conversation. Well done for taking part!'
        : 'Tu as pratiqué une courte conversation. Bravo pour ta participation !',
      encouragement: inEnglish
        ? 'Every conversation helps you build confidence.'
        : 'Chaque conversation t’aide à prendre confiance.',
      strengths: [
        inEnglish
          ? 'You took part and tried to answer.'
          : 'Tu as participé et tu as essayé de répondre.',
      ],
      tips: [
        inEnglish
          ? 'Practice the same scenario again to feel more confident.'
          : 'Refais le même scénario pour te sentir plus à l’aise.',
      ],
      errors: [],
    }
  }

  throw new Error(`Unknown mock route: ${method} ${path}`)
}