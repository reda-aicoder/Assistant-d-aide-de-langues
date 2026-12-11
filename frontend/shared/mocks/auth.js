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
  'restaurant-fr': { id: 'restaurant-fr', title: 'Au restaurant', language: 'fr', min_level: 'A1', description: 'Commander un repas', opening_message: 'Bonjour ! Que souhaitez-vous commander ?', class_id: null, vocabulary: [] },
  'travel-fr': { id: 'travel-fr', title: 'En voyage', language: 'fr', min_level: 'A1', description: 'Demander son chemin', opening_message: 'Bonjour ! Où souhaitez-vous aller ?', class_id: null, vocabulary: [] },
  'hospital-fr': { id: 'hospital-fr', title: 'À l’hôpital', language: 'fr', min_level: 'A2', description: 'Expliquer comment tu te sens', opening_message: 'Bonjour. Que puis-je faire pour vous ?', class_id: null, vocabulary: [] },
  'job-fr': { id: 'job-fr', title: 'Entretien d’embauche', language: 'fr', min_level: 'B1', description: 'Parler de ton expérience', opening_message: 'Bonjour, pouvez-vous vous présenter ?', class_id: null, vocabulary: [] },
  'restaurant-en': { id: 'restaurant-en', title: 'At the restaurant', language: 'en', min_level: 'A1', description: 'Order a meal', opening_message: 'Hello! What would you like to order?', class_id: null, vocabulary: [] },
  'travel-en': { id: 'travel-en', title: 'On a trip', language: 'en', min_level: 'A1', description: 'Ask for directions', opening_message: 'Hello! Where would you like to go?', class_id: null, vocabulary: [] },
  'hospital-en': { id: 'hospital-en', title: 'At the hospital', language: 'en', min_level: 'A2', description: 'Describe how you feel', opening_message: 'Hello. How can I help you?', class_id: null, vocabulary: [] },
  'job-en': { id: 'job-en', title: 'Job interview', language: 'en', min_level: 'B1', description: 'Talk about your experience', opening_message: 'Hello, could you introduce yourself?', class_id: null, vocabulary: [] },
}

let demoClass = null
let nextSessionNumber = 1
const demoStudents = []
const sessions = new Map()
const assignments = []
let currentUser = null

export async function mockAuthRequest({ path, method, body, responseType }) {
  await wait(400)

  if (responseType === 'blob' && method === 'GET' && path.endsWith('/report.pdf')) {
    return new Blob(['%PDF-1.4\n% development mock report\n%%EOF'], { type: 'application/pdf' })
  }

  if (method === 'GET' && path === '/health') return { status: 'ok' }

  if (method === 'POST' && path === '/auth/login') {
    currentUser = createMockUser(body)
    return {
      access_token: 'demo-token',
      token_type: 'bearer',
      user: createMockUser(body),
    }
  }

  if (method === 'POST' && path === '/auth/register') {
    currentUser = createMockUser(body)
    return {
      access_token: 'demo-token',
      token_type: 'bearer',
      user: createMockUser(body),
    }
  }

  if (method === 'GET' && path === '/auth/me') {
    return currentUser || createMockUser({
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
      teacher_id: 'demo-teacher-id',
      join_code: 'FR25AB',
    }
    demoStudents.length = 0

    return {
      ...demoClass,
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

    return { id: demoClass.id, name: demoClass.name, teacher_id: demoClass.teacher_id }
  }

  const studentsMatch = path.match(/^\/classes\/([^/]+)\/students$/)
  if (method === 'GET' && studentsMatch) {
    return demoStudents
  }

  if (method === 'GET' && path.startsWith('/scenarios')) {
    const query = new URLSearchParams(path.split('?')[1] || '')
    return Object.values(scenarios).filter((scenario) => (!query.get('language') || scenario.language === query.get('language')) && (!query.get('class_id') || scenario.class_id === query.get('class_id') || scenario.class_id === null))
  }
  if (method === 'POST' && path === '/scenarios') {
    const item = { ...body, id: `demo-scenario-${Date.now()}` }; scenarios[item.id] = item; return item
  }
  const scenarioMatch = path.match(/^\/scenarios\/([^/?]+)/)
  if (scenarioMatch && method === 'PUT') { scenarios[scenarioMatch[1]] = { ...body, id: scenarioMatch[1] }; return scenarios[scenarioMatch[1]] }
  if (scenarioMatch && method === 'DELETE') { delete scenarios[scenarioMatch[1]]; return { deleted: true } }
  if (method === 'GET' && path === '/me/assignments') return assignments.map((item) => ({ ...item, status: 'pending' }))
  const classAssignments = path.match(/^\/classes\/([^/]+)\/assignments$/)
  if (classAssignments && method === 'GET') return assignments.filter((item) => item.class_id === classAssignments[1])
  if (classAssignments && method === 'POST') { const item = { ...body, id: `demo-assignment-${Date.now()}`, class_id: classAssignments[1] }; assignments.push(item); return item }
  const dashboardMatch = path.match(/^\/classes\/([^/]+)\/dashboard$/)
  if (dashboardMatch && method === 'GET') return { class_id: dashboardMatch[1], students_count: demoStudents.length, sessions_count: sessions.size, active_students_7d: demoStudents.length, students: demoStudents.map((item) => ({ ...item, sessions: 0, last_activity: null, errors_per_session: 0, struggling: false })), top_errors: [] }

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
      history: [{ role: 'agent', text: scenario.opening_message }],
      assignment_id: body.assignment_id,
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
    session.history.push({ role: 'student', text: body.text })
    const reply = session.scenario.language === 'en' ? 'Great! Can you tell me a little more?' : 'Très bien ! Peux-tu m’en dire un peu plus ?'
    session.history.push({ role: 'agent', text: reply })

    return {
      reply,
      turn_index: session.turnCount,
      flagged: false,
    }
  }

  const helpMatch = path.match(/^\/sessions\/([^/]+)\/help$/)
  if (method === 'POST' && helpMatch) return { suggestions: ['Pourriez-vous parler plus lentement ?', 'Pouvez-vous donner un exemple ?', 'Je voudrais en savoir plus.'] }
  const translateMatch = path.match(/^\/sessions\/([^/]+)\/translate$/)
  if (method === 'POST' && translateMatch) return { word: body.word, translation: body.word }
  if (method === 'GET' && path === '/me/sessions') return [...sessions.entries()].map(([id, item]) => ({ id, session_id: id, scenario_id: item.scenario.id, scenario: item.scenario, level: item.level, assignment_id: item.assignment_id, history: item.history, transcript: item.history, recap: item.recap || null, created_at: new Date().toISOString(), ended_at: item.ended ? new Date().toISOString() : null, status: item.ended ? 'ended' : 'active' }))
  const sessionGet = path.match(/^\/sessions\/([^/]+)$/)
  if (sessionGet && method === 'GET') { const item = sessions.get(sessionGet[1]); return { id: sessionGet[1], session_id: sessionGet[1], scenario_id: item.scenario.id, scenario: item.scenario, level: item.level, assignment_id: item.assignment_id, history: item.history, transcript: item.history, recap: item.recap || null, created_at: new Date().toISOString(), ended_at: null, status: item.ended ? 'ended' : 'active' } }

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

    session.recap = {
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
    return session.recap
  }

  throw new Error(`Unknown mock route: ${method} ${path}`)
}
