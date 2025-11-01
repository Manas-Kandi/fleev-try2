import { useEffect, useState } from 'react'
import { Box, Heading, Stack, Text, Tag, HStack } from '@chakra-ui/react'
import { Activity } from '../api'

export default function ActivityView() {
  const [items, setItems] = useState<any[]>([])
  const load = async () => setItems(await Activity.list())
  useEffect(() => {
    load()
    const t = setInterval(load, 3000)
    return () => clearInterval(t)
  }, [])
  return (
    <Stack p={4} spacing={4}>
      <Heading size="md">Activity</Heading>
      <Stack>
        {items.map(a => (
          <Box key={a.id} p={3} borderWidth="1px" borderRadius="md">
            <HStack justify="space-between">
              <Text>{a.message}</Text>
              <Tag colorScheme={a.status === 'success' ? 'green' : a.status === 'error' ? 'red' : a.status === 'needs_attention' ? 'orange' : 'blue'}>{a.status}</Tag>
            </HStack>
            <Text fontSize="sm" color="gray.500">{a.kind} • {new Date(a.created_at).toLocaleString()}</Text>
          </Box>
        ))}
      </Stack>
    </Stack>
  )
}

