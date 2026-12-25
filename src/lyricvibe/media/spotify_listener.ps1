Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]

function Await($asyncOp, $type) {
    if (-not $asyncOp) { return $null }
    $asTask = $asTaskGeneric.MakeGenericMethod($type)
    $netTask = $asTask.Invoke($null, @($asyncOp))
    $netTask.Wait(350) | Out-Null
    if ($netTask.IsCompleted) { return $netTask.Result }
    return $null
}

[Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager, Windows.Media, ContentType = WindowsRuntime] | Out-Null
$managerOp = [Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager]::RequestAsync()
$manager = Await $managerOp ([Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager])

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$epoch = [DateTimeOffset]::new(1970, 1, 1, 0, 0, 0, [TimeSpan]::Zero)

$lastTitle = ""
$lastArtist = ""
$lastAlbum = ""
$lastSessionId = ""
$lastTimelineUpdate = $null
$lastEndTime = $null
$lastPlaybackStatus = $null

$loopCount = 0

while ($true) {
    $loopCount++
    if ($loopCount -ge 3000) {
        $loopCount = 0
        [GC]::Collect(1)
    }
    try {
        if (-not $manager) {
            $managerOp = [Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager]::RequestAsync()
            $manager = Await $managerOp ([Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager])
        }

        $sessions = if ($manager) { $manager.GetSessions() } else { @() }
        $spotifySession = $null
        $playingSession = $null
        foreach ($s in $sessions) {
            if ($s.SourceAppUserModelId -match "Spotify") {
                if (-not $spotifySession) { $spotifySession = $s }
                $pb = $s.GetPlaybackInfo()
                if ($pb -and $pb.PlaybackStatus -eq [Windows.Media.Control.GlobalSystemMediaTransportControlsSessionPlaybackStatus]::Playing) {
                    $playingSession = $s
                    break
                }
            }
        }
        if ($playingSession) {
            $spotifySession = $playingSession
        }
        if (-not $spotifySession -and $manager) {
            $curr = $manager.GetCurrentSession()
            if ($curr -and $curr.SourceAppUserModelId -match "Spotify") {
                $spotifySession = $curr
            }
        }

        if ($spotifySession) {
            $playbackInfo = $spotifySession.GetPlaybackInfo()
            $timeline = $spotifySession.GetTimelineProperties()
            $sessionId = $spotifySession.SourceAppUserModelId
            $tlUpdated = if ($timeline) { $timeline.LastUpdatedTime } else { $null }
            $tlEnd = if ($timeline) { $timeline.EndTime } else { $null }
            $pbStatus = if ($playbackInfo) { $playbackInfo.PlaybackStatus } else { $null }

            $needsMediaRefresh = (
                (-not $lastTitle) -or
                ($sessionId -ne $lastSessionId) -or
                ($tlUpdated -ne $lastTimelineUpdate) -or
                ($tlEnd -ne $lastEndTime) -or
                ($pbStatus -ne $lastPlaybackStatus) -or
                (($loopCount % 6) -eq 0)
            )

            $media = $null
            if ($needsMediaRefresh) {
                $mediaOp = $spotifySession.TryGetMediaPropertiesAsync()
                $media = Await $mediaOp ([Windows.Media.Control.GlobalSystemMediaTransportControlsSessionMediaProperties])
                $lastSessionId = $sessionId
                $lastTimelineUpdate = $tlUpdated
                $lastEndTime = $tlEnd
                $lastPlaybackStatus = $pbStatus
                if ($media -and $media.Title) {
                    $lastTitle = $media.Title
                    $lastArtist = $media.Artist
                    $lastAlbum = $media.AlbumTitle
                }
                # Re-sample playbackInfo and timeline right after potential async wait
                $playbackInfo = $spotifySession.GetPlaybackInfo()
                $timeline = $spotifySession.GetTimelineProperties()
            }

            $isPlaying = ($playbackInfo -and $playbackInfo.PlaybackStatus -eq [Windows.Media.Control.GlobalSystemMediaTransportControlsSessionPlaybackStatus]::Playing)
            $rate = if ($playbackInfo -and $playbackInfo.PlaybackRate -and $playbackInfo.PlaybackRate -gt 0) { [double]$playbackInfo.PlaybackRate } else { 1.0 }

            $currentTrack = if ($media -and $media.Title) { $media.Title } elseif ($lastTitle) { $lastTitle } else { "" }
            $currentArtist = if ($media -and $media.Artist) { $media.Artist } elseif ($lastArtist) { $lastArtist } else { "" }
            $currentAlbum = if ($media -and $media.AlbumTitle) { $media.AlbumTitle } elseif ($lastAlbum) { $lastAlbum } else { "" }

            $nowOffset = [DateTimeOffset]::UtcNow
            $sampledEpoch = ($nowOffset - $epoch).TotalSeconds
            $pos = 0.0
            $updatedEpoch = 0.0
            if ($timeline) {
                $pos = $timeline.Position.TotalSeconds
                if ($timeline.LastUpdatedTime) {
                    $updatedEpoch = ($timeline.LastUpdatedTime - $epoch).TotalSeconds
                }
                # SMTC Position is FROZEN at last state-change (play/pause/seek).
                # Compute TRUE real-time position by adding elapsed * playback rate since LastUpdatedTime.
                if ($isPlaying -and $timeline.LastUpdatedTime) {
                    $elapsed = ($nowOffset - $timeline.LastUpdatedTime).TotalSeconds
                    $durLimit = if ($timeline -and $timeline.EndTime.TotalSeconds -gt 0) { $timeline.EndTime.TotalSeconds + 60 } else { 7200 }
                    if ($elapsed -gt 0 -and $elapsed -lt $durLimit) {
                        $pos = $pos + ($elapsed * $rate)
                    }
                }
            }

            $dur = if ($timeline) { $timeline.EndTime.TotalSeconds } else { 0.0 }
            if ($pos -lt 0) { $pos = 0.0 }
            if ($updatedEpoch -lt 0) { $updatedEpoch = 0.0 }
            if ($dur -lt 0) { $dur = 0.0 }
            # Clamp position to duration
            if ($dur -gt 0 -and $pos -gt $dur) { $pos = $dur }

            $data = @{
                is_playing = $isPlaying
                track = $currentTrack
                artist = $currentArtist
                album = $currentAlbum
                position = [math]::Round($pos, 4)
                updated_at = [math]::Round($updatedEpoch, 4)
                sampled_at = [math]::Round($sampledEpoch, 4)
                duration = [math]::Round($dur, 3)
            }
            [Console]::WriteLine(($data | ConvertTo-Json -Compress))
        } else {
            $lastTitle = ""
            $lastArtist = ""
            $lastAlbum = ""
            $lastSessionId = ""
            $lastTimelineUpdate = $null
            $lastEndTime = $null
            $lastPlaybackStatus = $null
            [Console]::WriteLine('{"is_playing":false,"track":"","artist":"","album":"","position":0,"updated_at":0,"sampled_at":0,"duration":0}')
        }
    } catch {
        $manager = $null
        $spotifySession = $null
        $lastSessionId = ""
        $lastTimelineUpdate = $null
        $lastEndTime = $null
        $lastPlaybackStatus = $null
        [Console]::WriteLine('{"is_playing":false,"track":"","artist":"","album":"","position":0,"updated_at":0,"sampled_at":0,"duration":0}')
    }
    Start-Sleep -Milliseconds 80
}
