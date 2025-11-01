import { useEffect, useState } from 'react'
import { Box, Button, Heading, HStack, Input, Stack, Text, useToast } from '@chakra-ui/react'
import { Goals } from '../api'

export default function GoalsView() {
  const [items, setItems] = useState<any[]>([])
  const [title, setTitle] = useState('Optimize inventory for bookstore')
  const toast = useToast()

  const load = async () => setItems(await Goals.list())
  useEffect(() => {
    load()
  }, [])

  const create = async () => {
    const g = await Goals.create({ title })
    toast({ title: 'Goal created', status: 'success' })
    await load()
    await Goals.plan(g.id)
    toast({ title: 'Plan generated', status: 'info' })
  }

  const run = async (id: number) => {
    const res = await Goals.run(id)
    toast({ title: `Run: ${res.status}`, status: res.status === 'completed' ? 'success' : 'warning' })
    await load()
  }

  return (
    <Stack p={4} spacing={4}>
      <Heading size="md">Goals</Heading>
      <HStack>
        <Input value={title} onChange={e => setTitle(e.target.value)} placeholder="Enter goal" />
        <Button onClick={create} colorScheme="blue">Create + Plan</Button>
      </HStack>
      <Stack>
        {items.map(g => (
          <Box key={g.id} p={3} borderWidth="1px" borderRadius="md">
            <HStack justify="space-between">
              <Text>#{g.id} — {g.title}</Text>
              <HStack>
                <Text color="gray.500">{g.status}</Text>
                <Button size="sm" onClick={() => run(g.id)}>Run</Button>
              </HStack>
            </HStack>
          </Box>
        ))}
      </Stack>
    </Stack>
  )
}

