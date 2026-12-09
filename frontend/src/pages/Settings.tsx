import { useEffect, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { profileApi } from '../api/profile.api'
import { api } from '../api/axios'
import { Button } from '../components/ui/Button'
import { Input } from '../components/ui/Input'
import { Select } from '../components/ui/Select'

export default function Settings() {
  const qc = useQueryClient()
  const { data: profile } = useQuery({ queryKey: ['profile', 'me'], queryFn: profileApi.me })

  const [timezone, setTimezone] = useState('UTC')
  const [collegePref, setCollegePref] = useState('any')
  const [currentPassword, setCurrentPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [statusMsg, setStatusMsg] = useState<string | null>(null)

  useEffect(() => {
    if (profile) {
      setTimezone(profile.timezone || 'UTC')
      setCollegePref(profile.college_preference || 'any')
    }
  }, [profile])

  const savePrefsMutation = useMutation({
    mutationFn: () => profileApi.update({ timezone, college_preference: collegePref }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['profile', 'me'] })
      setStatusMsg('Preferences saved.')
    },
    onError: () => setStatusMsg('Failed to save preferences.'),
  })

  const changePasswordMutation = useMutation({
    mutationFn: () =>
      api.post('/auth/change-password/', {
        old_password: currentPassword,
        new_password: newPassword,
      }),
    onSuccess: () => {
      setCurrentPassword('')
      setNewPassword('')
      setStatusMsg('Password updated successfully.')
    },
    onError: () => setStatusMsg('Failed to update password. Check your current password.'),
  })

  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-[#0A0A0A]">Settings</h1>
        <p className="mt-1 text-sm text-[#52525B]">Manage your preferences, timezone, and account security.</p>
      </div>

      {statusMsg && (
        <div className="rounded-lg border border-[#E5E7EB] bg-white px-4 py-3 text-sm text-[#0A0A0A]">
          {statusMsg}
        </div>
      )}

      <section className="rounded-xl border border-[#E5E7EB] bg-white p-6 space-y-4">
        <h2 className="text-base font-semibold text-[#0A0A0A]">Matching &amp; Timezone Preferences</h2>
        <div className="space-y-3">
          <div>
            <label className="mb-1 block text-xs font-medium text-[#52525B]">Timezone</label>
            <Input value={timezone} onChange={(e) => setTimezone(e.target.value)} placeholder="e.g. Asia/Kolkata, UTC" />
          </div>
          <div>
            <label className="mb-1 block text-xs font-medium text-[#52525B]">College Preference</label>
            <Select value={collegePref} onChange={(e) => setCollegePref(e.target.value)}>
              <option value="any">Any college</option>
              <option value="same_college">Same college only</option>
            </Select>
          </div>
          <Button onClick={() => savePrefsMutation.mutate()} disabled={savePrefsMutation.isPending}>
            {savePrefsMutation.isPending ? 'Saving...' : 'Save Preferences'}
          </Button>
        </div>
      </section>

      <section className="rounded-xl border border-[#E5E7EB] bg-white p-6 space-y-4">
        <h2 className="text-base font-semibold text-[#0A0A0A]">Change Password</h2>
        <div className="space-y-3">
          <Input
            type="password"
            placeholder="Current password"
            value={currentPassword}
            onChange={(e) => setCurrentPassword(e.target.value)}
          />
          <Input
            type="password"
            placeholder="New password"
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
          />
          <Button
            onClick={() => changePasswordMutation.mutate()}
            disabled={!currentPassword || !newPassword || changePasswordMutation.isPending}
          >
            {changePasswordMutation.isPending ? 'Updating...' : 'Update Password'}
          </Button>
        </div>
      </section>
    </div>
  )
}
