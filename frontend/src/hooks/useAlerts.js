import { useState, useEffect, useCallback } from 'react'
import { api } from '../api/client'

export function useAlerts() {
  const [alerts, setAlerts] = useState([])
  const [evaluation, setEvaluation] = useState([])
  const [loading, setLoading] = useState(true)

  const fetch = useCallback(async () => {
    setLoading(true)
    try {
      const [alertsData, evalData] = await Promise.all([
        api.getAlerts(),
        api.evaluateAlerts(),
      ])
      setAlerts(alertsData)
      setEvaluation(evalData.results || [])
    } catch {
      setAlerts([])
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetch()
  }, [fetch])

  const createAlert = async (rule) => {
    await api.createAlert(rule)
    await fetch()
  }

  const deleteAlert = async (id) => {
    await api.deleteAlert(id)
    await fetch()
  }

  const updateAlert = async (id, rule) => {
    await api.updateAlert(id, rule)
    await fetch()
  }

  return { alerts, evaluation, loading, createAlert, deleteAlert, updateAlert, refetch: fetch }
}
