<template>
  <div class="alert-list">
    <div v-if="!data.length" class="alert-empty">暂无预警信息</div>
    <div
      v-for="alert in data"
      :key="alert.id"
      class="alert-item"
      :class="alert.severity"
    >
      <div class="alert-description">
        <span class="severity-badge" :class="alert.severity">
          {{ severityLabel(alert.severity) }}
        </span>
        {{ alert.description }}
      </div>
      <div class="alert-time">{{ formatTime(alert.triggered_at) }}</div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  data: { type: Array, default: () => [] }
})

function severityLabel(severity) {
  const map = { high: '严重', medium: '警告', low: '提示' }
  return map[severity] || severity
}

function formatTime(t) {
  if (!t) return ''
  return t.replace('T', ' ').slice(0, 19)
}
</script>

<style scoped>
.alert-empty {
  text-align: center;
  color: #484f58;
  padding: 40px 0;
}
</style>
