import { useCallback, useEffect, useState } from 'react'
import { XP_REWARDS } from '../data/levels.js'

const STORAGE_KEY = 'betgo-progress-v1'

export const initialState = {
  session: {
    authComplete: false,
    onboardingComplete: false,
    name: '',
    email: '',
    mode: 'learn', // 'learn' | 'test'
  },
  xp: 2450,
  streak: 7,
  balance: 1000,
  completedLessons: ['f-1', 'f-2'],
  quizResults: { 'f-1': { correct: 3, total: 3 }, 'f-2': { correct: 2, total: 3 } },
  missionProgress: { 'm-1': 1, 'm-2': 2, 'm-3': 0, 'm-4': 1 },
  claimedMissions: [],
  achievements: ['ach-1', 'ach-2', 'ach-9'],
  simulationHistory: [
    { id: 'sim-0', match: 'Real Madrid vs Barcelona', pick: 'home', stake: 50, result: 'win', delta: 42, date: '2026-04-01' },
    { id: 'sim-1', match: 'Liverpool vs Arsenal', pick: 'away', stake: 30, result: 'loss', delta: -30, date: '2026-04-02' },
  ],
  fantasyLineups: [],
  settings: { sound: true, notifications: true, compact: false },
  lastVisit: null,
}

function load() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return initialState
    const saved = JSON.parse(raw)
    return {
      ...initialState,
      ...saved,
      session: { ...initialState.session, ...(saved.session || {}) },
      settings: { ...initialState.settings, ...(saved.settings || {}) },
    }
  } catch {
    return initialState
  }
}

export function useAppState() {
  const [state, setState] = useState(load)

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state))
  }, [state])

  const patch = useCallback((updater) => {
    setState((prev) => (typeof updater === 'function' ? updater(prev) : { ...prev, ...updater }))
  }, [])

  const addXp = useCallback((amount, reason) => {
    setState((prev) => ({ ...prev, xp: prev.xp + amount, _lastXp: { amount, reason, at: Date.now() } }))
  }, [])

  const completeLesson = useCallback((lessonId, quizCorrect = null, quizTotal = null) => {
    setState((prev) => {
      const firstTime = !prev.completedLessons.includes(lessonId)
      const quizResults =
        quizCorrect == null ? prev.quizResults : { ...prev.quizResults, [lessonId]: { correct: quizCorrect, total: quizTotal } }
      let xp = prev.xp
      if (firstTime) {
        xp += XP_REWARDS.lessonCompleted
        if (quizCorrect != null && quizTotal != null && quizCorrect > 0) {
          xp += quizCorrect * XP_REWARDS.quizCorrect
          if (quizCorrect === quizTotal) xp += XP_REWARDS.quizPerfect
        }
      } else if (quizCorrect != null && quizTotal != null) {
        const prevBest = prev.quizResults[lessonId]?.correct ?? -1
        if (quizCorrect > prevBest) xp += (quizCorrect - Math.max(prevBest, 0)) * XP_REWARDS.quizCorrect
      }
      const completedLessons = firstTime ? [...prev.completedLessons, lessonId] : prev.completedLessons
      const missionProgress = { ...prev.missionProgress }
      if (firstTime) missionProgress['m-1'] = (missionProgress['m-1'] || 0) + 1
      if (quizCorrect != null) missionProgress['m-2'] = (missionProgress['m-2'] || 0) + quizCorrect
      return { ...prev, xp, completedLessons, quizResults, missionProgress }
    })
  }, [])

  const runSimulation = useCallback((entry) => {
    setState((prev) => {
      const record = {
        id: `sim-${Date.now()}`,
        date: new Date().toISOString().slice(0, 10),
        ...entry,
      }
      return {
        ...prev,
        balance: Math.max(0, prev.balance + (entry.delta || 0)),
        xp: prev.xp + XP_REWARDS.simulationRun,
        simulationHistory: [record, ...prev.simulationHistory],
        missionProgress: { ...prev.missionProgress, 'm-3': (prev.missionProgress['m-3'] || 0) + 1 },
      }
    })
  }, [])

  const saveFantasyLineup = useCallback((lineup) => {
    setState((prev) => ({
      ...prev,
      xp: prev.xp + XP_REWARDS.fantasyLineup,
      fantasyLineups: [{ id: `fx-${Date.now()}`, at: Date.now(), players: lineup }, ...prev.fantasyLineups],
    }))
  }, [])

  const claimMission = useCallback((missionId, xpReward) => {
    setState((prev) => {
      if (prev.claimedMissions.includes(missionId)) return prev
      return {
        ...prev,
        xp: prev.xp + xpReward,
        claimedMissions: [...prev.claimedMissions, missionId],
      }
    })
  }, [])

  const registerLiveView = useCallback(() => {
    setState((prev) => ({
      ...prev,
      missionProgress: { ...prev.missionProgress, 'm-4': Math.max(prev.missionProgress['m-4'] || 0, 1) },
    }))
  }, [])

  const unlockAchievements = useCallback((ids) => {
    setState((prev) => {
      const fresh = ids.filter((id) => !prev.achievements.includes(id))
      if (!fresh.length) return prev
      return { ...prev, achievements: [...prev.achievements, ...fresh] }
    })
  }, [])

  const updateSession = useCallback((sessionPatch) => {
    setState((prev) => ({ ...prev, session: { ...prev.session, ...sessionPatch } }))
  }, [])

  const updateSettings = useCallback((settingsPatch) => {
    setState((prev) => ({ ...prev, settings: { ...prev.settings, ...settingsPatch } }))
  }, [])

  const resetProgress = useCallback(() => {
    setState({ ...initialState, session: { ...initialState.session, authComplete: true, onboardingComplete: true } })
  }, [])

  const logout = useCallback(() => {
    setState((prev) => ({
      ...initialState,
      xp: prev.xp,
      streak: prev.streak,
      balance: prev.balance,
      completedLessons: prev.completedLessons,
      quizResults: prev.quizResults,
      missionProgress: prev.missionProgress,
      claimedMissions: prev.claimedMissions,
      achievements: prev.achievements,
      simulationHistory: prev.simulationHistory,
      fantasyLineups: prev.fantasyLineups,
      session: { ...initialState.session },
    }))
  }, [])

  return {
    state,
    patch,
    addXp,
    completeLesson,
    runSimulation,
    saveFantasyLineup,
    claimMission,
    registerLiveView,
    unlockAchievements,
    updateSession,
    updateSettings,
    resetProgress,
    logout,
  }
}
