// SPDX-License-Identifier: Apache-2.0
use super::{allocate, Error, Graph};
use alloc::vec::Vec;

const SINGLE: u16 = u16::MAX;
const UNREACHABLE: u8 = u8::MAX;

/// One reachability bit for single-predecessor states and one edge ordinal for
/// each branching state. Replaying a block overwrites every cell before use.
pub(super) struct PackedParents {
    slots: Vec<u16>,
    reachability: Vec<u8>,
    choices: Vec<u8>,
    single_stride: usize,
    branch_stride: usize,
}

impl PackedParents {
    pub(super) fn allocate(graph: Graph<'_>, rows: usize) -> Result<Self, Error> {
        let single_stride = graph.classes.len().div_ceil(8);
        let mut slots = allocate(graph.classes.len(), SINGLE)?;
        let mut branch_stride = 0;
        for (pair, slot) in graph.pointers.windows(2).zip(&mut slots) {
            let degree = pair[1] - pair[0];
            if degree > u32::from(UNREACHABLE) {
                return Err(Error::Capacity);
            }
            if degree > 1 {
                *slot = branch_stride as u16;
                branch_stride += 1;
            }
        }
        Ok(Self {
            slots,
            reachability: allocate(rows * single_stride, 0)?,
            choices: allocate(rows * branch_stride, UNREACHABLE)?,
            single_stride,
            branch_stride,
        })
    }

    pub(super) fn fits(&self, graph: Graph<'_>, rows: usize) -> bool {
        self.slots.len() == graph.classes.len()
            && self.reachability.len() >= rows * self.single_stride
            && self.choices.len() >= rows * self.branch_stride
            && graph
                .pointers
                .windows(2)
                .zip(&self.slots)
                .all(|(pair, &slot)| {
                    let degree = pair[1] - pair[0];
                    degree <= u32::from(UNREACHABLE) && (degree == 1) == (slot == SINGLE)
                })
    }

    pub(super) fn write(&mut self, row: usize, state: usize, start: usize, edge: Option<usize>) {
        let slot = self.slots[state];
        if slot == SINGLE {
            let byte = &mut self.reachability[row * self.single_stride + state / 8];
            let mask = 1u8 << (state % 8);
            *byte &= !mask;
            if edge.is_some() {
                *byte |= mask;
            }
        } else {
            self.choices[row * self.branch_stride + usize::from(slot)] =
                edge.map_or(UNREACHABLE, |index| (index - start) as u8);
        }
    }

    pub(super) fn read(&self, graph: Graph<'_>, row: usize, state: usize) -> Option<u16> {
        let slot = self.slots[state];
        let start = graph.pointers[state] as usize;
        let edge = if slot == SINGLE {
            let byte = self.reachability[row * self.single_stride + state / 8];
            (byte & (1u8 << (state % 8)) != 0).then_some(start)?
        } else {
            let index = self.choices[row * self.branch_stride + usize::from(slot)];
            if index == UNREACHABLE {
                return None;
            }
            let edge = start + usize::from(index);
            (edge < graph.pointers[state + 1] as usize).then_some(edge)?
        };
        Some(graph.previous[edge])
    }

    pub(super) fn payload_bytes(&self) -> usize {
        self.slots.capacity() * 2 + self.reachability.capacity() + self.choices.capacity()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn replay_overwrites_reachability_and_refuses_invalid_edge_ordinals() {
        let graph = Graph {
            pointers: &[0, 1, 2, 4],
            previous: &[0, 1, 0, 2],
            log_probabilities: &[0.0; 4],
            classes: &[0, 1, 2],
            initial_log_probability: 0.0,
        };
        let mut packed = PackedParents::allocate(graph, 2).unwrap();
        packed.write(0, 0, 0, Some(0));
        packed.write(0, 1, 1, Some(1));
        packed.write(0, 2, 2, Some(3));
        assert_eq!(packed.read(graph, 0, 2), Some(2));
        assert_eq!(packed.read(graph, 1, 2), None);

        packed.write(0, 0, 0, None);
        assert_eq!(packed.read(graph, 0, 0), None);
        assert_eq!(packed.read(graph, 0, 1), Some(1));
        packed.write(0, 2, 2, None);
        assert_eq!(packed.read(graph, 0, 2), None);
        packed.choices[0] = 2;
        assert_eq!(packed.read(graph, 0, 2), None);
    }
}
