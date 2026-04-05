import { useState, useEffect, useCallback } from 'react'
import { api } from '../api/client'

export function useSummary(params = {}) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const key = JSON.stringify(params)

  const fetch = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.getSummary(params)
      setData(result)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key])

  useEffect(() => {
    fetch()
  }, [fetch])

  return { data, loading, error, refetch: fetch }
}

export function useCostData(params = {}) {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)
  const key = JSON.stringify(params)

  useEffect(() => {
    setLoading(true)
    api.getCostData(params)
      .then((r) => setData(r.data || []))
      .catch(() => setData([]))
      .finally(() => setLoading(false))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key])

  return { data, loading }
}

export function useLatencyData(params = {}) {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)
  const key = JSON.stringify(params)

  useEffect(() => {
    setLoading(true)
    api.getLatencyData(params)
      .then((r) => setData(r.data || []))
      .catch(() => setData([]))
      .finally(() => setLoading(false))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key])

  return { data, loading }
}

export function useModelsData(params = {}) {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)
  const key = JSON.stringify(params)

  useEffect(() => {
    setLoading(true)
    api.getModelsData(params)
      .then((r) => setData(r.data || []))
      .catch(() => setData([]))
      .finally(() => setLoading(false))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key])

  return { data, loading }
}

export function useErrorsData(params = {}) {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)
  const key = JSON.stringify(params)

  useEffect(() => {
    setLoading(true)
    api.getErrorsData(params)
      .then((r) => setData(r.data || []))
      .catch(() => setData([]))
      .finally(() => setLoading(false))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key])

  return { data, loading }
}

export function useTokensData(params = {}) {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)
  const key = JSON.stringify(params)

  useEffect(() => {
    setLoading(true)
    api.getTokensData(params)
      .then((r) => setData(r.data || []))
      .catch(() => setData([]))
      .finally(() => setLoading(false))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key])

  return { data, loading }
}
