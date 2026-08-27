from datetime import datetime, timedelta


class CheatingAnalyzer:
    def __init__(self):
        self.violation_weights = {
            'NO_FACE_DETECTED': 0.7,
            'MULTIPLE_FACES_DETECTED': 1.0,
            'LOOKING_AWAY_LEFT': 0.3,
            'LOOKING_AWAY_RIGHT': 0.3,
            'EYES_CLOSED_EXTENDED': 0.5,
            'MOBILE_PHONE_DETECTED': 1.0,
            'BOOK_DETECTED': 0.8,
            'VOICE_DETECTED': 0.6,
            'TAB_SWITCH': 0.9,
            'COPY_PASTE': 0.7,
        }
        self.alert_threshold = 0.6
        self.recent_alerts = {}
        self.cooldown_seconds = 10

    def can_alert(self, violation_type):
        now = datetime.now()
        if violation_type in self.recent_alerts:
            if now - self.recent_alerts[violation_type] < timedelta(seconds=self.cooldown_seconds):
                return False
        self.recent_alerts[violation_type] = now
        return True

    def analyze_frame(self, face_result, eye_result, object_result, audio_result):
        alerts = []
        cheating_score = 0.0
        total_weight = 0.0

        modules = [
            ('face', face_result),
            ('eye', eye_result),
            ('object', object_result),
            ('audio', audio_result)
        ]

        for module_name, result in modules:
            if result and result.get('alert'):
                alert_type = result['alert']
                weight = self.violation_weights.get(alert_type, 0.5)

                if self.can_alert(alert_type):
                    alerts.append({
                        'type': alert_type,
                        'severity': weight,
                        'module': module_name,
                        'timestamp': datetime.now().isoformat(),
                        'details': self._get_alert_details(result)
                    })

                cheating_score += weight
                total_weight += 1.0

        if total_weight > 0:
            normalized_score = min(cheating_score / max(total_weight, 1.0), 1.0)
        else:
            normalized_score = 0.0

        return {
            'alerts': alerts,
            'cheating_score': round(normalized_score, 2),
            'is_suspicious': normalized_score >= self.alert_threshold,
            'high_severity': any(a['severity'] >= 0.8 for a in alerts)
        }

    def _get_alert_details(self, result):
        if result.get('phone_detected'):
            return 'Mobile phone detected in frame'
        if result.get('book_detected'):
            return 'Book detected in frame'
        if result.get('multiple_faces'):
            return f'Multiple faces detected ({result.get("face_count")} faces)'
        if not result.get('face_present'):
            return 'No face detected - student may be absent'
        if result.get('looking_away'):
            return 'Student looking away from screen'
        if result.get('eye_closed'):
            return 'Eyes closed for extended period'
        if result.get('voice_detected'):
            return 'Voice/sound detected'
        return 'Suspicious activity detected'

    def generate_report(self, violations, duration_minutes):
        if not violations:
            return {
                'total_violations': 0,
                'cheating_score': 0.0,
                'verdict': 'Clean'
            }

        severity_by_type = {}
        for v in violations:
            vtype = v['violation_type']
            severity_by_type.setdefault(vtype, []).append(v['severity'])

        total_score = sum(
            sum(sev_list) / len(sev_list) * self.violation_weights.get(vtype, 0.5)
            for vtype, sev_list in severity_by_type.items()
        )

        num_categories = len(severity_by_type)
        normalized_score = min(total_score / max(num_categories, 1), 1.0)

        if normalized_score < 0.3:
            verdict = 'Clean'
        elif normalized_score < 0.6:
            verdict = 'Suspicious'
        else:
            verdict = 'Cheating Detected'

        return {
            'total_violations': len(violations),
            'unique_types': list(severity_by_type.keys()),
            'cheating_score': round(normalized_score, 2),
            'verdict': verdict
        }
