import { useEffect, useState } from 'react'
import { Box, Button, Heading, HStack, Stack, Tag, Text, useToast } from '@chakra-ui/react'
import { Approvals } from '../api'

export default function ApprovalsView() {
  const [items, setItems] = useState<any[]>([])
  const toast = useToast()
  const load = async () => setItems(await Approvals.list('pending'))
  useEffect(() => { load(); const t = setInterval(load, 5000); return () => clearInterval(t) }, [])
  const approve = async (id: number) => { await Approvals.approve(id); toast({ title: 'Approved', status: 'success' }); load() }
  const deny = async (id: number) => { await Approvals.deny(id); toast({ title: 'Denied', status: 'info' }); load() }
  return (
    <Stack p={4} spacing={4}>
      <Heading size="md">Approvals</Heading>
      <Stack>
        {items.map(a => (
          <Box key={a.id} p={3} borderWidth="1px" borderRadius="md">
            <HStack justify="space-between">
              <Text>#{a.id} — {a.kind}</Text>
              <Tag colorScheme="orange">{a.status}</Tag>
            </HStack>
            <Text fontSize="sm" color="gray.600">{JSON.stringify(a.context)}</Text>
            <HStack mt={2}>
              <Button size="sm" colorScheme="green" onClick={() => approve(a.id)}>Approve</Button>
              <Button size="sm" variant="outline" onClick={() => deny(a.id)}>Deny</Button>
            </HStack>
          </Box>
        ))}
      </Stack>
    </Stack>
  )
}

